from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func
from typing import List, Optional

from app.db.base import get_db
from app.models.event import Event
from app.schemas.event import EventIngest, EventResponse
from app.services.event_normalizer import normalize
from app.core.redis_client import publish_event
from app.services.detection.pipeline import run_detection_pipeline

router = APIRouter(prefix="/events", tags=["events"])

@router.post("/ingest", response_model=EventResponse)
async def ingest_event(payload: EventIngest, db: AsyncSession = Depends(get_db)):
    normalized = normalize(payload)

    event = Event(
        event_type=normalized.event_type,
        source_ip=normalized.source_ip,
        dest_ip=normalized.dest_ip,
        source_port=normalized.source_port,
        dest_port=normalized.dest_port,
        user_id=normalized.user_id,
        severity=normalized.severity,
        payload=normalized.payload,
        simulation_id=normalized.simulation_id,
        timestamp=normalized.timestamp,
    )
    db.add(event)
    await db.commit()
    await db.refresh(event)

    # Build event dict for detectors
    event_dict = {
        "id": event.id,
        "event_type": event.event_type,
        "source_ip": event.source_ip,
        "dest_ip": event.dest_ip,
        "dest_port": event.dest_port,
        "user_id": event.user_id,
        "payload": event.payload,
        "simulation_id": event.simulation_id,
        "timestamp": event.timestamp.isoformat(),
    }

    # Run IDS pipeline (non-blocking)
    await run_detection_pipeline(event_dict, db)

    # Publish raw event to stream
    await publish_event(event.id, {
        "event_type": event.event_type,
        "severity": event.severity,
        "source_ip": event.source_ip,
        "timestamp": event.timestamp.isoformat(),
    })

    return event

@router.get("/", response_model=List[EventResponse])
async def list_events(
    limit: int = Query(50, le=200),
    offset: int = 0,
    event_type: Optional[str] = None,
    severity: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    q = select(Event).order_by(desc(Event.timestamp)).limit(limit).offset(offset)
    if event_type:
        q = q.where(Event.event_type == event_type)
    if severity:
        q = q.where(Event.severity == severity)
    result = await db.execute(q)
    return result.scalars().all()

@router.get("/stats")
async def event_stats(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Event.severity, func.count(Event.id)).group_by(Event.severity)
    )
    rows = result.all()
    return {"by_severity": {row[0]: row[1] for row in rows}}