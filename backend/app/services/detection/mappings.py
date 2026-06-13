KILL_CHAIN_MAP = {
    "scan.host_discovery":        "Reconnaissance",
    "scan.port":                  "Reconnaissance",
    "scan.service_enum":          "Reconnaissance",
    "scan.dir_traversal":         "Reconnaissance",
    "phishing.email_sent":        "Delivery",
    "phishing.click":             "Delivery",
    "phishing.cred_submit":       "Exploitation",
    "auth.brute_force":           "Exploitation",
    "auth.login_failed":          "Exploitation",
    "auth.login_success":         "Installation",
    "exploit.sqli":               "Exploitation",
    "exploit.xss":                "Exploitation",
    "exploit.cmdi":               "Exploitation",
    "access.privilege_esc":       "Actions on Objectives",
    "access.lateral_move":        "Actions on Objectives",
    "insider.abnormal_access":    "Actions on Objectives",
    "insider.unauthorized_access":"Actions on Objectives",
    "insider.bulk_download":      "Actions on Objectives",
    "data.exfil":                 "Actions on Objectives",
}

MITRE_MAP = {
    "scan.port":                  ("Reconnaissance",        "T1046 - Network Service Scanning"),
    "scan.host_discovery":        ("Reconnaissance",        "T1018 - Remote System Discovery"),
    "scan.service_enum":          ("Reconnaissance",        "T1046 - Network Service Scanning"),
    "scan.dir_traversal":         ("Discovery",             "T1083 - File and Directory Discovery"),
    "phishing.email_sent":        ("Initial Access",        "T1566.001 - Spearphishing Attachment"),
    "phishing.click":             ("Initial Access",        "T1566.002 - Spearphishing Link"),
    "phishing.cred_submit":       ("Credential Access",     "T1056 - Input Capture"),
    "auth.brute_force":           ("Credential Access",     "T1110.001 - Password Guessing"),
    "auth.login_failed":          ("Credential Access",     "T1110 - Brute Force"),
    "auth.login_success":         ("Initial Access",        "T1078 - Valid Accounts"),
    "exploit.sqli":               ("Initial Access",        "T1190 - Exploit Public Facing App"),
    "exploit.xss":                ("Initial Access",        "T1190 - Exploit Public Facing App"),
    "exploit.cmdi":               ("Execution",             "T1059 - Command and Scripting Interpreter"),
    "access.privilege_esc":       ("Privilege Escalation",  "T1068 - Exploitation for Privilege Escalation"),
    "access.lateral_move":        ("Lateral Movement",      "T1021 - Remote Services"),
    "insider.abnormal_access":    ("Collection",            "T1005 - Data from Local System"),
    "insider.bulk_download":      ("Exfiltration",          "T1030 - Data Transfer Size Limits"),
    "insider.unauthorized_access":("Privilege Escalation",  "T1078 - Valid Accounts"),
    "data.exfil":                 ("Exfiltration",          "T1041 - Exfiltration Over C2 Channel"),
}

def get_kill_chain_stage(event_type: str) -> str | None:
    return KILL_CHAIN_MAP.get(event_type)

def get_mitre(event_type: str) -> tuple[str | None, str | None]:
    mapping = MITRE_MAP.get(event_type)
    if mapping:
        return mapping[0], mapping[1]
    return None, None