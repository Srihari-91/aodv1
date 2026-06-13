import random
from .base import BaseSimulator

PHISHING_TEMPLATES = [
    {
        "name": "IT Password Reset",
        "subject": "Urgent: Reset your corporate password",
        "lure_domain": "it-support-portal.fake.local",
    },
    {
        "name": "HR Payroll Update",
        "subject": "Action required: Verify your payroll details",
        "lure_domain": "hr-payroll-update.fake.local",
    },
    {
        "name": "VPN Access Renewal",
        "subject": "Your VPN access expires in 24 hours",
        "lure_domain": "vpn-renewal-corp.fake.local",
    },
    {
        "name": "CEO Wire Transfer",
        "subject": "Confidential: Urgent wire transfer needed",
        "lure_domain": "cfo-urgent-request.fake.local",
    },
]

class PhishingSimulator(BaseSimulator):
    async def run(self):
        cfg = self.config
        targets = cfg.get("targets", self._generate_targets(5))
        template = random.choice(PHISHING_TEMPLATES)
        click_rate = cfg.get("click_rate", 0.4)
        submit_rate = cfg.get("submit_rate", 0.3)

        source_ip = "10.10.99.1"  # simulated attacker

        # Step 1 — send phishing emails
        for target in targets:
            await self.emit(
                event_type="phishing.email_sent",
                source_ip=source_ip,
                user_id=target["email"],
                payload={
                    "template": template["name"],
                    "subject": template["subject"],
                    "lure_domain": template["lure_domain"],
                    "recipient": target["email"],
                },
            )
            await self.delay(0.3)

        # Step 2 — simulate clicks
        clicked = []
        for target in targets:
            if random.random() < click_rate:
                clicked.append(target)
                await self.emit(
                    event_type="phishing.click",
                    source_ip=target["ip"],
                    user_id=target["email"],
                    payload={
                        "lure_domain": template["lure_domain"],
                        "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
                        "referrer": "email_client",
                    },
                )
                await self.delay(0.4)

        # Step 3 — simulate credential submissions
        for target in clicked:
            if random.random() < submit_rate:
                await self.emit(
                    event_type="phishing.cred_submit",
                    source_ip=target["ip"],
                    user_id=target["email"],
                    payload={
                        "lure_domain": template["lure_domain"],
                        "submitted_username": target["email"],
                        "password_length": random.randint(6, 16),
                        "form_action": f"http://{template['lure_domain']}/capture",
                    },
                )
                await self.delay(0.3)

    def _generate_targets(self, count: int) -> list:
        names = ["alice", "bob", "charlie", "diana", "evan", "fiona", "george"]
        return [
            {
                "email": f"{random.choice(names)}{i}@corp.local",
                "ip": f"192.168.1.{random.randint(10, 50)}",
            }
            for i in range(count)
        ]