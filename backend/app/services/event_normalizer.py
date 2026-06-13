from datetime import datetime
from app.schemas.event import EventIngest

SEVERITY_MAP = {
    "scan.port": "low",
    "scan.service_enum": "low",
    "auth.login_failed": "medium",
    "auth.brute_force": "high",
    "auth.login_success": "info",
    "phishing.email_sent": "info",
    "phishing.click": "medium",
    "phishing.cred_submit": "high",
    "exploit.sqli": "high",
    "exploit.xss": "medium",
    "exploit.cmdi": "critical",
    "access.privilege_esc": "critical",
    "access.lateral_move": "high",
    "data.exfil": "critical",
    "insider.abnormal_access": "medium",
}


def normalize(raw: EventIngest) -> EventIngest:

    if raw.severity == "info" and raw.event_type in SEVERITY_MAP:
        raw.severity = SEVERITY_MAP[raw.event_type]

    if raw.timestamp is None:
        raw.timestamp = datetime.utcnow()

    # Convert timezone-aware timestamps to naive UTC
    if raw.timestamp.tzinfo is not None:
        raw.timestamp = raw.timestamp.replace(tzinfo=None)

    raw.payload["_normalized_at"] = datetime.utcnow().isoformat()
    raw.payload["_event_category"] = raw.event_type.split(".")[0]

    return raw