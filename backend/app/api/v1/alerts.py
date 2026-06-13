from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func
from typing import Optional

from app.db.base import get_db
from app.models.alert import Alert

router = APIRouter(prefix="/alerts", tags=["alerts"])

@router.get("/")
async def list_alerts(
    limit: int = Query(50, le=200),
    severity: Optional[str] = None,
    status: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    q = select(Alert).order_by(desc(Alert.created_at)).limit(limit)
    if severity:
        q = q.where(Alert.severity == severity)
    if status:
        q = q.where(Alert.status == status)
    result = await db.execute(q)
    alerts = result.scalars().all()
    return [_serialize(a) for a in alerts]

@router.get("/stats")
async def alert_stats(db: AsyncSession = Depends(get_db)):
    by_sev = await db.execute(
        select(Alert.severity, func.count(Alert.id)).group_by(Alert.severity)
    )
    by_method = await db.execute(
        select(Alert.detection_method, func.count(Alert.id)).group_by(Alert.detection_method)
    )
    by_tactic = await db.execute(
        select(Alert.mitre_tactic, func.count(Alert.id))
        .where(Alert.mitre_tactic.isnot(None))
        .group_by(Alert.mitre_tactic)
    )
    return {
        "by_severity":         {r[0]: r[1] for r in by_sev.all()},
        "by_detection_method": {r[0]: r[1] for r in by_method.all()},
        "by_mitre_tactic":     {r[0]: r[1] for r in by_tactic.all()},
    }

@router.patch("/{alert_id}/status")
async def update_status(alert_id: str, body: dict, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Alert).where(Alert.id == alert_id))
    alert = result.scalar_one_or_none()
    if not alert:
        return {"error": "not found"}
    alert.status = body.get("status", alert.status)
    await db.commit()
    return {"id": alert_id, "status": alert.status}

def _serialize(a: Alert) -> dict:
    return {
        "id": a.id,
        "event_id": a.event_id,
        "simulation_id": a.simulation_id,
        "alert_type": a.alert_type,
        "detection_method": a.detection_method,
        "severity": a.severity,
        "confidence": a.confidence,
        "risk_score": a.risk_score,
        "mitre_tactic": a.mitre_tactic,
        "mitre_technique": a.mitre_technique,
        "kill_chain_stage": a.kill_chain_stage,
        "source_ip": a.source_ip,
        "description": a.description,
        "status": a.status,
        "created_at": a.created_at.isoformat(),
    }