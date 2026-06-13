import asyncio
import uuid
from datetime import datetime
from typing import Any
import httpx

INGEST_URL = "http://localhost:8000/api/v1/events/ingest"

class BaseSimulator:
    def __init__(self, simulation_id: str, config: dict):
        self.simulation_id = simulation_id
        self.config = config

    async def emit(self, event_type: str, source_ip: str, payload: dict,
                   severity: str = "info", dest_ip: str | None = None,
                   dest_port: int | None = None, user_id: str | None = None):
        data = {
            "event_type": event_type,
            "source_ip": source_ip,
            "dest_ip": dest_ip,
            "dest_port": dest_port,
            "severity": severity,
            "payload": payload,
            "simulation_id": self.simulation_id,
            "user_id": user_id,
            "timestamp": datetime.utcnow().isoformat(),
        }
        async with httpx.AsyncClient() as client:
            try:
                await client.post(INGEST_URL, json=data, timeout=5)
            except Exception as e:
                print(f"[emit error] {e}")

    async def delay(self, seconds: float = 0.5):
        await asyncio.sleep(seconds)

    async def run(self):
        raise NotImplementedError