import random
from datetime import datetime, timedelta
from .base import BaseSimulator

SENSITIVE_RESOURCES = [
    "/hr/salary-data.xlsx",
    "/finance/q4-projections.pdf",
    "/engineering/source-code.zip",
    "/legal/contracts/",
    "/customers/pii-export.csv",
]

class InsiderThreatSimulator(BaseSimulator):
    async def run(self):
        insider_ip = self.config.get("insider_ip", f"192.168.1.{random.randint(20, 40)}")
        user_id = self.config.get("user_id", "jane.doe@corp.local")
        scenario = self.config.get("scenario", "data_theft")

        if scenario == "data_theft":
            await self._data_theft(insider_ip, user_id)
        elif scenario == "privilege_abuse":
            await self._privilege_abuse(insider_ip, user_id)
        elif scenario == "after_hours":
            await self._after_hours_access(insider_ip, user_id)

    async def _data_theft(self, ip: str, user_id: str):
        # Normal login
        await self.emit(
            "auth.login_success", ip,
            {"username": user_id, "protocol": "web", "normal_hours": False,
             "login_time": "02:14:00"},
            user_id=user_id,
        )
        await self.delay(0.4)

        # Mass access to sensitive resources
        accessed = random.sample(SENSITIVE_RESOURCES, random.randint(3, 5))
        for resource in accessed:
            await self.emit(
                "insider.abnormal_access", ip,
                {"resource": resource, "action": "read",
                 "volume_mb": random.randint(10, 500),
                 "user_role": "analyst",
                 "resource_classification": "confidential"},
                user_id=user_id,
            )
            await self.delay(0.3)

        # Large download
        await self.emit(
            "insider.bulk_download", ip,
            {"files_downloaded": len(accessed),
             "total_mb": random.randint(100, 2000),
             "destination": "USB_device",
             "normal_daily_avg_mb": 12},
            user_id=user_id,
        )
        await self.delay(0.4)

        # Upload to external service
        await self.emit(
            "data.exfil", ip,
            {"destination": "dropbox.com",
             "bytes_transferred": random.randint(100000, 2000000),
             "protocol": "HTTPS",
             "anomaly": "first_time_destination"},
            user_id=user_id,
        )

    async def _privilege_abuse(self, ip: str, user_id: str):
        await self.emit(
            "auth.login_success", ip,
            {"username": user_id, "protocol": "web"},
            user_id=user_id,
        )
        await self.delay(0.3)

        # Access resources outside role
        for resource in SENSITIVE_RESOURCES[:3]:
            await self.emit(
                "insider.unauthorized_access", ip,
                {"resource": resource, "user_role": "junior_analyst",
                 "required_role": "senior_analyst",
                 "access_granted": True,
                 "reason": "misconfigured_acl"},
                user_id=user_id,
            )
            await self.delay(0.3)

        # Attempt privilege escalation
        await self.emit(
            "access.privilege_esc", ip,
            {"from_role": "analyst", "to_role": "admin",
             "method": "role_misconfiguration",
             "success": True},
            user_id=user_id,
        )

    async def _after_hours_access(self, ip: str, user_id: str):
        # Login at unusual hour
        await self.emit(
            "auth.login_success", ip,
            {"username": user_id, "hour": 3,
             "normal_hours": "09:00-18:00",
             "anomaly": "outside_normal_hours"},
            user_id=user_id,
        )
        await self.delay(0.4)

        for resource in random.sample(SENSITIVE_RESOURCES, 2):
            await self.emit(
                "insider.abnormal_access", ip,
                {"resource": resource, "hour": 3,
                 "baseline_access_this_hour": 0,
                 "anomaly_score": round(random.uniform(0.7, 0.95), 2)},
                user_id=user_id,
            )
            await self.delay(0.3)