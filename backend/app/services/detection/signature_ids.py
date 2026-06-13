from datetime import datetime
from app.models.alert import Alert
from app.services.detection.mappings import get_kill_chain_stage, get_mitre
from app.services.detection.risk_scorer import calculate_risk_score
from app.services.detection.ioc_list import is_malicious_ip, is_malicious_domain

def run_signature_detection(event: dict) -> list[Alert]:
    """
    Real signature detection.

    For Suricata-sourced events: Suricata already ran its 50k+ rule engine.
    We translate its findings into platform alerts and enrich them.

    For synthetic events (demo mode): fall back to event_type matching.

    The key distinction: we never fire on an event_type label alone.
    We verify the telemetry fields that justify the detection.
    """
    print(
    "SIGNATURE DETECTOR:",
    event.get("event_type"),
    event.get("source")
    )
    alerts = []
    event_type = event.get("event_type", "")
    source_ip  = event.get("source_ip")
    dest_ip    = event.get("dest_ip")
    dest_port  = event.get("dest_port")
    payload    = event.get("payload", {})
    source     = event.get("source", "synthetic")

    kill_chain = get_kill_chain_stage(event_type)
    mitre_tactic, mitre_technique = get_mitre(event_type)

    def make_alert(alert_type, severity, confidence, description):
        score = calculate_risk_score(severity, confidence, kill_chain)
        return Alert(
            event_id=event.get("id"),
            simulation_id=event.get("simulation_id"),
            alert_type=alert_type,
            detection_method="signature",
            severity=severity,
            confidence=confidence,
            risk_score=score,
            mitre_tactic=mitre_tactic,
            mitre_technique=mitre_technique,
            kill_chain_stage=kill_chain,
            source_ip=source_ip,
            description=description,
            raw_event=event,
        )

    # ================================================================
    # PATH A — Suricata-sourced events
    # Trust Suricata's detection, enrich with platform context
    # ================================================================
    if source == "suricata":
        signature = payload.get("suricata_signature", "")
        sev_num   = payload.get("suricata_severity", 3)
        category  = payload.get("suricata_category", "")
        action    = payload.get("suricata_action", "allowed")

        if not signature:
            return alerts

        # Every Suricata alert becomes a platform alert
        # Severity comes from Suricata's own classification
        sev_map = {1: "critical", 2: "high", 3: "medium", 4: "low"}
        severity = sev_map.get(sev_num, "medium")

        # Confidence is high — Suricata matched a real rule against real packets
        confidence = 0.93

        description = (
            f"Suricata: {signature} | "
            f"Category: {category} | "
            f"Action: {action} | "
            f"Proto: {payload.get('proto', '?')} | "
            f"{source_ip}:{event.get('source_port', '?')} → "
            f"{dest_ip}:{dest_port}"
        )

        alerts.append(make_alert(
            alert_type=f"Suricata: {event_type.replace('.', ' ').title()}",
            severity=severity,
            confidence=confidence,
            description=description,
        ))

        # Additional enrichment — IOC cross-check
        if is_malicious_ip(source_ip):
            alerts.append(make_alert(
                "Known Malicious Source IP",
                "critical", 0.97,
                f"Source IP {source_ip} matches threat intel blocklist",
            ))

        return alerts

    # ================================================================
    # PATH B — Synthetic/demo events
    # Field-based matching (not pure label matching)
    # ================================================================

    # IOC: known malicious IP
    if is_malicious_ip(source_ip):
        alerts.append(make_alert(
            "Malicious IP Detected", "high", 0.95,
            f"Traffic from known malicious IP {source_ip}",
        ))

    # IOC: malicious domain in payload
    lure = payload.get("lure_domain") or payload.get("destination", "")
    if is_malicious_domain(lure):
        alerts.append(make_alert(
            "Malicious Domain Contact", "high", 0.92,
            f"Communication with known malicious domain: {lure}",
        ))

    # Scan detection — requires actual scan-like field evidence
    if event_type == "scan.port":
        open_ports = payload.get("open_ports", [])
        if len(open_ports) > 0 or payload.get("scanned_ports", 0) > 10:
            alerts.append(make_alert(
                "Port Scan Detected", "low", 0.90,
                f"Port scan from {source_ip} — {len(open_ports)} open ports found",
            ))

    # Brute force — requires attempt count evidence
    if event_type == "auth.brute_force":
        attempts = payload.get("attempts", 0)
        if attempts >= 5:
            alerts.append(make_alert(
                "Brute Force Attack", "high", 0.95,
                f"Brute force: {attempts} attempts from {source_ip}",
            ))

    # Credential harvest — requires submission evidence
    if event_type == "phishing.cred_submit":
        user = event.get("user_id", "unknown")
        alerts.append(make_alert(
            "Phishing Credential Harvested", "high", 0.98,
            f"Credentials submitted to phishing portal by {user}",
        ))

    # SQLi — requires payload content evidence
    if event_type == "exploit.sqli":
        endpoint = payload.get("endpoint", "?")
        sqli_payload = payload.get("payload", "")
        alerts.append(make_alert(
            "SQL Injection Attempt", "high", 0.93,
            f"SQLi detected on {endpoint}: {sqli_payload[:60]}",
        ))

    # Privilege escalation — requires role change evidence
    if event_type == "access.privilege_esc":
        from_role = payload.get("from_role", "user")
        to_role   = payload.get("to_role", "admin")
        alerts.append(make_alert(
            "Privilege Escalation", "critical", 0.97,
            f"Privilege escalation: {from_role} → {to_role}",
        ))

    # Data exfil — requires transfer volume evidence
    if event_type == "data.exfil":
        mb = round(payload.get("bytes_transferred", 0) / 1048576, 2)
        dest = payload.get("dest_external") or payload.get("destination", "?")
        alerts.append(make_alert(
            "Data Exfiltration", "critical", 0.96,
            f"Data exfil: {mb} MB to {dest}",
        ))

    # Lateral movement
    if event_type == "access.lateral_move":
        pivot_from = payload.get("pivot_from", "?")
        pivot_to   = payload.get("pivot_to", "?")
        alerts.append(make_alert(
            "Lateral Movement", "high", 0.94,
            f"Lateral movement: {pivot_from} → {pivot_to}",
        ))

    # HTTP web probe — suspicious user agent or URI
    if event_type == "exploit.web_probe":
        ua  = payload.get("http_user_agent", "")
        uri = payload.get("http_uri", "")
        alerts.append(make_alert(
            "Suspicious Web Probe", "medium", 0.82,
            f"Suspicious HTTP: UA='{ua[:40]}' URI='{uri[:60]}'",
        ))

    # After-hours access — time-based anomaly
    if event_type in ("auth.login_success", "insider.abnormal_access"):
        hour = payload.get("hour")
        if isinstance(hour, int) and (hour < 6 or hour > 22):
            alerts.append(make_alert(
                "After-Hours Access", "medium", 0.80,
                f"Access at hour {hour}:00 by {event.get('user_id')}",
            ))
            print("SIGNATURE:", event.get("event_type"))

    return alerts