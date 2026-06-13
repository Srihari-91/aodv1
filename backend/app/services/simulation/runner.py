import asyncio
import uuid
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.simulation import Simulation
from app.db.base import AsyncSessionLocal
from .phishing import PhishingSimulator
from .intrusion import IntrusionSimulator
from .insider import InsiderThreatSimulator

SIMULATORS = {
    "phishing":  PhishingSimulator,
    "intrusion": IntrusionSimulator,
    "insider":   InsiderThreatSimulator,
}

async def launch_simulation(sim_type: str, config: dict, user_id: str) -> str:
    sim_id = str(uuid.uuid4())

    async with AsyncSessionLocal() as db:
        sim = Simulation(
            id=sim_id,
            sim_type=sim_type,
            config=config,
            status="running",
            launched_by=user_id,
            started_at=datetime.utcnow(),
        )
        db.add(sim)
        await db.commit()

    # Run simulation in background
    asyncio.create_task(_run(sim_id, sim_type, config))
    return sim_id

async def _run(sim_id: str, sim_type: str, config: dict):
    klass = SIMULATORS.get(sim_type)
    if not klass:
        return

    try:
        simulator = klass(simulation_id=sim_id, config=config)
        await simulator.run()
        status = "completed"
    except Exception as e:
        print(f"[simulation error] {sim_id}: {e}")
        status = "failed"

    async with AsyncSessionLocal() as db:
        result = await db.execute(select(Simulation).where(Simulation.id == sim_id))
        sim = result.scalar_one_or_none()
        if sim:
            sim.status = status
            sim.ended_at = datetime.utcnow()
            await db.commit()