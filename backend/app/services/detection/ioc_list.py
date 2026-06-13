# Simulated IOC lists — in production these come from threat intel feeds

MALICIOUS_IPS = {
    "185.220.101.1",
    "10.10.99.1",      # our simulated attacker
    "45.33.32.156",
    "198.20.69.74",
    "194.165.16.11",
}

MALICIOUS_DOMAINS = {
    "it-support-portal.fake.local",
    "hr-payroll-update.fake.local",
    "vpn-renewal-corp.fake.local",
    "cfo-urgent-request.fake.local",
    "malware-c2.evil.com",
    "phish-kit.ru",
}

SUSPICIOUS_PORTS = {4444, 1337, 31337, 6666, 9999}

def is_malicious_ip(ip: str | None) -> bool:
    return ip in MALICIOUS_IPS if ip else False

def is_malicious_domain(domain: str | None) -> bool:
    if not domain:
        return False
    return any(domain.endswith(d) or domain == d for d in MALICIOUS_DOMAINS)

def is_suspicious_port(port: int | None) -> bool:
    return port in SUSPICIOUS_PORTS if port else False