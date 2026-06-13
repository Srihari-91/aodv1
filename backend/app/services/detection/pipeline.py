from sqlalchemy.ext.asyncio import AsyncSession
from app.models.alert import Alert
from app.services.detection.signature_ids import run_signature_detection
from app.services.detection.anomaly_ids import run_anomaly_detection
from app.core.redis_client import get_redis
import json

async def run_detection_pipeline(event: dict, db: AsyncSession) -> list[Alert]:
    alerts: list[Alert] = []

    # Run both detectors
    alerts += run_signature_detection(event)
    alerts += run_anomaly_detection(event)

    print(
    "PIPELINE:",
    event["event_type"],
    "ALERTS:",
    len(alerts)
    )

    if not alerts:
        return []

    # Persist all alerts
    for alert in alerts:
        db.add(alert)
    await db.commit()
    for alert in alerts:
        await db.refresh(alert)

    # Publish to Redis for WebSocket broadcast
    r = await get_redis()
    for alert in alerts:
        await r.xadd("alerts:stream", {
            "alert_id":       alert.id,
            "alert_type":     alert.alert_type,
            "severity":       alert.severity,
            "risk_score":     str(alert.risk_score),
            "source_ip":      alert.source_ip or "",
            "kill_chain":     alert.kill_chain_stage or "",
            "mitre_tactic":   alert.mitre_tactic or "",
            "description":    alert.description or "",
            "detection_method": alert.detection_method,
        }, maxlen=5000)
        print("PIPELINE:", event["event_type"])

    return alerts