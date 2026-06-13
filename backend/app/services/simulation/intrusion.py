import random
from .base import BaseSimulator

COMMON_PORTS = [21, 22, 23, 25, 53, 80, 443, 445, 1433, 3306, 3389, 5432, 8080, 8443]
WEB_ENDPOINTS = ["/admin", "/login", "/api/users", "/wp-admin", "/phpmyadmin", "/.env"]
SQL_PAYLOADS = [
    "' OR '1'='1",
    "'; DROP TABLE users; --",
    "' UNION SELECT username,password FROM users --",
]
XSS_PAYLOADS = [
    "<script>alert('xss')</script>",
    "<img src=x onerror=alert(1)>",
]

class IntrusionSimulator(BaseSimulator):
    async def run(self):
        attack_type = self.config.get("attack_type", "full_chain")
        attacker_ip = self.config.get("attacker_ip", f"10.0.{random.randint(1,9)}.{random.randint(2,254)}")
        target_ip = self.config.get("target_ip", "192.168.10.5")

        if attack_type in ("full_chain", "recon"):
            await self._recon(attacker_ip, target_ip)
        if attack_type in ("full_chain", "brute_force"):
            await self._brute_force(attacker_ip, target_ip)
        if attack_type in ("full_chain", "web_attacks"):
            await self._web_attacks(attacker_ip, target_ip)
        if attack_type in ("full_chain", "post_exploit"):
            await self._post_exploit(attacker_ip, target_ip)

    async def _recon(self, attacker_ip: str, target_ip: str):
        # Host discovery
        await self.emit(
            "scan.host_discovery", attacker_ip,
            {"method": "ICMP", "hosts_found": random.randint(3, 15)},
            dest_ip=target_ip,
        )
        await self.delay(0.4)

        # Port scan
        open_ports = random.sample(COMMON_PORTS, random.randint(3, 8))
        await self.emit(
            "scan.port", attacker_ip,
            {"scanned_ports": len(COMMON_PORTS), "open_ports": open_ports,
             "scan_type": "SYN", "duration_ms": random.randint(800, 3000)},
            dest_ip=target_ip,
        )
        await self.delay(0.5)

        # Service enumeration
        services = {str(p): random.choice(["ssh", "http", "https", "mysql", "rdp"])
                    for p in open_ports[:4]}
        await self.emit(
            "scan.service_enum", attacker_ip,
            {"services": services, "os_guess": "Linux 4.x / Ubuntu 20.04"},
            dest_ip=target_ip,
        )
        await self.delay(0.3)

    async def _brute_force(self, attacker_ip: str, target_ip: str):
        users = ["admin", "root", "administrator", "test", "user"]
        total_attempts = random.randint(40, 120)

        await self.emit(
            "auth.brute_force", attacker_ip,
            {"attempts": total_attempts, "target_users": users,
             "protocol": "SSH", "tool": "hydra-sim"},
            dest_ip=target_ip, dest_port=22,
        )
        await self.delay(0.5)

        # Simulate individual failures
        for _ in range(min(5, total_attempts)):
            await self.emit(
                "auth.login_failed", attacker_ip,
                {"username": random.choice(users), "protocol": "SSH",
                 "reason": "invalid_password"},
                dest_ip=target_ip, dest_port=22,
            )
            await self.delay(0.2)

        # Eventual success
        if random.random() > 0.3:
            await self.emit(
                "auth.login_success", attacker_ip,
                {"username": random.choice(users), "protocol": "SSH",
                 "auth_method": "password", "note": "after_brute_force"},
                dest_ip=target_ip, dest_port=22,
            )
            await self.delay(0.3)

    async def _web_attacks(self, attacker_ip: str, target_ip: str):
        # Directory traversal
        await self.emit(
            "scan.dir_traversal", attacker_ip,
            {"endpoints_probed": WEB_ENDPOINTS,
             "found": random.sample(WEB_ENDPOINTS, 2)},
            dest_ip=target_ip, dest_port=80,
        )
        await self.delay(0.4)

        # SQL injection
        await self.emit(
            "exploit.sqli", attacker_ip,
            {"endpoint": random.choice(WEB_ENDPOINTS),
             "payload": random.choice(SQL_PAYLOADS),
             "response_code": random.choice([200, 500, 403])},
            dest_ip=target_ip, dest_port=80,
        )
        await self.delay(0.4)

        # XSS
        await self.emit(
            "exploit.xss", attacker_ip,
            {"endpoint": "/search",
             "payload": random.choice(XSS_PAYLOADS),
             "reflected": random.choice([True, False])},
            dest_ip=target_ip, dest_port=80,
        )
        await self.delay(0.3)

    async def _post_exploit(self, attacker_ip: str, target_ip: str):
        # Privilege escalation
        await self.emit(
            "access.privilege_esc", attacker_ip,
            {"from_role": "www-data", "to_role": "root",
             "technique": "sudo_misconfig", "cve": "CVE-2021-4034-sim"},
            dest_ip=target_ip,
        )
        await self.delay(0.5)

        # Lateral movement
        pivot_ip = f"192.168.10.{random.randint(6, 20)}"
        await self.emit(
            "access.lateral_move", attacker_ip,
            {"pivot_from": target_ip, "pivot_to": pivot_ip,
             "method": "pass_the_hash", "tool": "mimikatz-sim"},
            dest_ip=pivot_ip,
        )
        await self.delay(0.4)

        # Data exfiltration
        await self.emit(
            "data.exfil", attacker_ip,
            {"bytes_transferred": random.randint(50000, 5000000),
             "dest_external": f"185.{random.randint(1,254)}.{random.randint(1,254)}.1",
             "protocol": "HTTPS", "files": ["passwd", "shadow", "db_dump.sql"]},
            dest_ip=target_ip,
        )