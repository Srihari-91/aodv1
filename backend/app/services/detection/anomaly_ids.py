from datetime import datetime, timedelta
from collections import defaultdict

from app.models.alert import Alert
from app.services.detection.mappings import get_kill_chain_stage, get_mitre
from app.services.detection.risk_scorer import calculate_risk_score

# In-memory counters (Phase 5 will move this to Redis)
_scan_counts: dict[str, list] = defaultdict(list)
_login_fail_counts: dict[str, list] = defaultdict(list)
_event_counts: dict[str, list] = defaultdict(list)

# Alert deduplication cache
_last_alert_time: dict[str, datetime] = {}

SCAN_THRESHOLD = 3         # scans from same IP within 60s
LOGIN_FAIL_THRESHOLD = 5   # failed logins within 60s
BURST_THRESHOLD = 20       # any event type within 30s

# Prevent identical alerts from firing repeatedly
ALERT_COOLDOWN_SECONDS = 300  # 5 minutes


def run_anomaly_detection(event: dict) -> list[Alert]:
    alerts = []

    event_type = event.get("event_type", "")
    source_ip = event.get("source_ip") or "unknown"

    now = datetime.utcnow()
    window_60 = now - timedelta(seconds=60)
    window_30 = now - timedelta(seconds=30)

    # ==========================================================
    # Scan frequency anomaly
    # ==========================================================
    if event_type.startswith("scan."):
        _scan_counts[source_ip].append(now)
        _scan_counts[source_ip] = [
            t for t in _scan_counts[source_ip]
            if t > window_60
        ]

        if len(_scan_counts[source_ip]) >= SCAN_THRESHOLD:

            cooldown_key = f"scan:{source_ip}"
            last_alert = _last_alert_time.get(cooldown_key)

            if (
                last_alert is None
                or (now - last_alert).total_seconds() > ALERT_COOLDOWN_SECONDS
            ):
                _last_alert_time[cooldown_key] = now

                kill_chain = get_kill_chain_stage(event_type)
                mitre_tactic, mitre_technique = get_mitre(event_type)
                score = calculate_risk_score(
                    "medium",
                    0.82,
                    kill_chain
                )

                alerts.append(
                    Alert(
                        event_id=event.get("id"),
                        simulation_id=event.get("simulation_id"),
                        alert_type="Scanning Burst Detected",
                        detection_method="anomaly",
                        severity="medium",
                        confidence=0.82,
                        risk_score=score,
                        mitre_tactic=mitre_tactic,
                        mitre_technique=mitre_technique,
                        kill_chain_stage=kill_chain,
                        source_ip=source_ip,
                        description=(
                            f"Anomaly: {len(_scan_counts[source_ip])} "
                            f"scan events from {source_ip} in 60s"
                        ),
                        raw_event=event,
                    )
                )

    # ==========================================================
    # Login failure burst
    # ==========================================================
    if event_type == "auth.login_failed":
        _login_fail_counts[source_ip].append(now)

        _login_fail_counts[source_ip] = [
            t for t in _login_fail_counts[source_ip]
            if t > window_60
        ]

        if len(_login_fail_counts[source_ip]) >= LOGIN_FAIL_THRESHOLD:

            cooldown_key = f"login_fail:{source_ip}"
            last_alert = _last_alert_time.get(cooldown_key)

            if (
                last_alert is None
                or (now - last_alert).total_seconds() > ALERT_COOLDOWN_SECONDS
            ):
                _last_alert_time[cooldown_key] = now

                score = calculate_risk_score(
                    "high",
                    0.88,
                    "Exploitation"
                )

                alerts.append(
                    Alert(
                        event_id=event.get("id"),
                        simulation_id=event.get("simulation_id"),
                        alert_type="Login Failure Burst",
                        detection_method="anomaly",
                        severity="high",
                        confidence=0.88,
                        risk_score=score,
                        mitre_tactic="Credential Access",
                        mitre_technique="T1110 - Brute Force",
                        kill_chain_stage="Exploitation",
                        source_ip=source_ip,
                        description=(
                            f"Anomaly: "
                            f"{len(_login_fail_counts[source_ip])} "
                            f"failed logins from {source_ip} in 60s"
                        ),
                        raw_event=event,
                    )
                )

    # ==========================================================
    # Ignore noisy events
    # ==========================================================
    if event_type in [
        "network.flow",
        "network.http",
    ]:
        return alerts

    # ==========================================================
    # General event burst anomaly
    # ==========================================================
    key = f"{source_ip}:{event_type}"

    _event_counts[key].append(now)

    _event_counts[key] = [
        t for t in _event_counts[key]
        if t > window_30
    ]

    last_alert = _last_alert_time.get(key)

    if (
        len(_event_counts[key]) >= BURST_THRESHOLD
        and (
            last_alert is None
            or (now - last_alert).total_seconds()
            > ALERT_COOLDOWN_SECONDS
        )
    ):
        _last_alert_time[key] = now

        score = calculate_risk_score(
            "medium",
            0.75,
            None
        )

        alerts.append(
            Alert(
                event_id=event.get("id"),
                simulation_id=event.get("simulation_id"),
                alert_type="Event Rate Anomaly",
                detection_method="anomaly",
                severity="medium",
                confidence=0.75,
                risk_score=score,
                source_ip=source_ip,
                description=(
                    f"Anomaly: "
                    f"{len(_event_counts[key])} "
                    f"'{event_type}' events "
                    f"from {source_ip} in 30s"
                ),
                raw_event=event,
            )
        )

    return alerts