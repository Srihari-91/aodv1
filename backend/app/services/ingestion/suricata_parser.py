from datetime import datetime
from typing import Optional
from app.schemas.event import EventIngest

# Map Suricata alert categories to your severity scale
SURICATA_SEVERITY_MAP = {
    1: "critical",   # Priority 1 — highest
    2: "high",
    3: "medium",
    4: "low",
}

# Map Suricata EVE event_type to your internal event_type taxonomy
EVE_TYPE_MAP = {
    "alert": None,       # determined from signature below
    "dns":   "network.dns",
    "http":  "network.http",
    "flow":  "network.flow",
    "ssh":   "network.ssh",
    "tls":   "network.tls",
    "smb":   "network.smb",
    "fileinfo": "network.fileinfo",
}

# Signature keyword → internal event_type mapping
# These match common Suricata rule signatures
SIGNATURE_EVENT_MAP = [
    ("SCAN",                "scan.port"),
    ("Nmap",                "scan.port"),
    ("port scan",           "scan.port"),
    ("SSH Scan",            "scan.port"),
    ("Brute Force",         "auth.brute_force"),
    ("brute force",         "auth.brute_force"),
    ("Hydra",               "auth.brute_force"),
    ("SQL Injection",       "exploit.sqli"),
    ("SQLI",                "exploit.sqli"),
    ("XSS",                 "exploit.xss"),
    ("Directory Traversal", "scan.dir_traversal"),
    ("Web Scan",            "scan.dir_traversal"),
    ("Nikto",               "scan.dir_traversal"),
    ("Privilege Escalation","access.privilege_esc"),
    ("Lateral Movement",    "access.lateral_move"),
    ("Exploit",             "exploit.generic"),
    ("Malware",             "malware.generic"),
    ("Trojan",              "malware.generic"),
    ("Backdoor",            "malware.generic"),
    ("C2",                  "access.c2_beacon"),
    ("Command and Control", "access.c2_beacon"),
    ("Data Exfiltration",   "data.exfil"),
    ("DDoS",                "network.ddos"),
    ("Flood",               "network.ddos"),
    ("Phishing",            "phishing.url"),
    ("User-Agent",          "scan.port"),     # Nmap user-agent signatures
]

def _infer_event_type_from_signature(signature: str) -> str:
    """Match Suricata signature text to internal event_type."""
    for keyword, event_type in SIGNATURE_EVENT_MAP:
        if keyword.lower() in signature.lower():
            return event_type
    return "ids.alert"  # fallback — unknown signature type

def parse_eve_alert(eve: dict) -> Optional[EventIngest]:
    """
    Parse a Suricata EVE JSON 'alert' record into a normalized EventIngest.
    This is the primary path for real IDS detections.
    """
    alert = eve.get("alert", {})
    signature = alert.get("signature", "")
    severity_num = alert.get("severity", 3)
    category = alert.get("category", "")

    event_type = _infer_event_type_from_signature(signature)
    severity = SURICATA_SEVERITY_MAP.get(severity_num, "medium")

    # Parse timestamp
    ts_raw = eve.get("timestamp", "")
    try:
        timestamp = datetime.fromisoformat(ts_raw.replace("Z", "+00:00"))
    except Exception:
        timestamp = datetime.utcnow()

    return EventIngest(
        event_type=event_type,
        source_ip=eve.get("src_ip"),
        dest_ip=eve.get("dest_ip"),
        source_port=eve.get("src_port"),
        dest_port=eve.get("dest_port"),
        severity=severity,
        timestamp=timestamp,
        payload={
            # Preserve full Suricata alert context
            "suricata_signature":    signature,
            "suricata_signature_id": alert.get("signature_id"),
            "suricata_category":     category,
            "suricata_severity":     severity_num,
            "suricata_action":       alert.get("action", "allowed"),
            "suricata_gid":          alert.get("gid"),
            "proto":                 eve.get("proto", ""),
            "app_proto":             eve.get("app_proto", ""),
            "raw_eve_type":          eve.get("event_type", ""),
            "_source":               "suricata",
        },
    )

def parse_eve_dns(eve: dict) -> Optional[EventIngest]:
    """Parse Suricata DNS log — useful for detecting C2, phishing domains."""
    dns = eve.get("dns", {})
    ts_raw = eve.get("timestamp", "")
    try:
        timestamp = datetime.fromisoformat(ts_raw.replace("Z", "+00:00"))
    except Exception:
        timestamp = datetime.utcnow()

    query = dns.get("rrname", "")
    from app.services.detection.ioc_list import is_malicious_domain
    severity = "high" if is_malicious_domain(query) else "info"

    return EventIngest(
        event_type="network.dns",
        source_ip=eve.get("src_ip"),
        dest_ip=eve.get("dest_ip"),
        source_port=eve.get("src_port"),
        dest_port=eve.get("dest_port"),
        severity=severity,
        timestamp=timestamp,
        payload={
            "dns_query":   query,
            "dns_type":    dns.get("type", ""),
            "dns_rrtype":  dns.get("rrtype", ""),
            "dns_answers": dns.get("answers", []),
            "proto":       eve.get("proto", ""),
            "_source":     "suricata",
        },
    )

def parse_eve_http(eve: dict) -> Optional[EventIngest]:
    """Parse Suricata HTTP log — useful for web attack detection."""
    http = eve.get("http", {})
    ts_raw = eve.get("timestamp", "")
    try:
        timestamp = datetime.fromisoformat(ts_raw.replace("Z", "+00:00"))
    except Exception:
        timestamp = datetime.utcnow()

    uri = http.get("url", "")
    user_agent = http.get("http_user_agent", "")
    
    if (
        "/api/v1/telemetry/ingest/suricata/batch" in uri
        or "python-requests" in user_agent.lower()
    ):
        suspicious_ua = False
        suspicious_uri = False
    # Basic heuristics on HTTP — real ML detection happens in the pipeline
    suspicious_ua = any(ua in user_agent.lower() for ua in [
    "sqlmap",
    "nikto",
    "nmap",
    "masscan",
    "zgrab",
    "hydra"
])
    suspicious_uri = any(p in uri.lower() for p in [
        "union+select", "' or ", "../", "etc/passwd", "<script", "cmd=", "exec(", "eval("
    ])

    if suspicious_ua or suspicious_uri:
        severity = "high"
        event_type = "exploit.web_probe"
    else:
        severity = "info"
        event_type = "network.http"

    return EventIngest(
        event_type=event_type,
        source_ip=eve.get("src_ip"),
        dest_ip=eve.get("dest_ip"),
        source_port=eve.get("src_port"),
        dest_port=eve.get("dest_port"),
        severity=severity,
        timestamp=timestamp,
        payload={
            "http_method":     http.get("http_method", ""),
            "http_uri":        uri,
            "http_user_agent": user_agent,
            "http_status":     http.get("status"),
            "http_hostname":   http.get("hostname", ""),
            "suspicious_ua":   suspicious_ua,
            "suspicious_uri":  suspicious_uri,
            "_source":         "suricata",
        },
    )

def parse_eve_flow(eve: dict) -> Optional[EventIngest]:
    """Parse Suricata flow records — high-volume, store only anomalous ones."""
    flow = eve.get("flow", {})
    pkts = flow.get("pkts_toserver", 0) + flow.get("pkts_toclient", 0)
    bytes_total = flow.get("bytes_toserver", 0) + flow.get("bytes_toclient", 0)

    # Skip tiny flows — not interesting
    if pkts < 10 and bytes_total < 1024:
        return None

    ts_raw = eve.get("timestamp", "")
    try:
        timestamp = datetime.fromisoformat(ts_raw.replace("Z", "+00:00"))
    except Exception:
        timestamp = datetime.utcnow()

    return EventIngest(
        event_type="network.flow",
        source_ip=eve.get("src_ip"),
        dest_ip=eve.get("dest_ip"),
        source_port=eve.get("src_port"),
        dest_port=eve.get("dest_port"),
        severity="info",
        timestamp=timestamp,
        payload={
            "proto":           eve.get("proto", ""),
            "app_proto":       eve.get("app_proto", ""),
            "flow_pkts":       pkts,
            "flow_bytes":      bytes_total,
            "flow_state":      flow.get("state", ""),
            "flow_reason":     flow.get("reason", ""),
            "_source":         "suricata",
        },
    )

def parse_eve_record(eve: dict) -> Optional[EventIngest]:
    """
    Main dispatcher. Takes one EVE JSON record, returns normalized EventIngest or None.
    Returns None for records we intentionally skip (tiny flows, etc).
    """
    eve_type = eve.get("event_type", "")

    if eve_type == "alert":
        return parse_eve_alert(eve)
    elif eve_type == "dns":
        return parse_eve_dns(eve)
    elif eve_type == "http":
        return parse_eve_http(eve)
    elif eve_type == "flow":
        return parse_eve_flow(eve)
    else:
        # stats, fileinfo, etc — skip
        return None