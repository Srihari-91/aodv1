from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc

from app.db.base import get_db
from app.models.simulation import Simulation
from app.schemas.simulation import SimulationLaunch, SimulationResponse
from app.services.simulation.runner import launch_simulation

router = APIRouter(prefix="/simulations", tags=["simulations"])

VALID_TYPES = {"phishing", "intrusion", "insider"}

@router.post("/launch", response_model=dict)
async def launch(payload: SimulationLaunch, db: AsyncSession = Depends(get_db)):
    if payload.sim_type not in VALID_TYPES:
        raise HTTPException(status_code=400, detail=f"Unknown sim_type. Use: {VALID_TYPES}")
    sim_id = await launch_simulation(payload.sim_type, payload.config, user_id="system")
    return {"simulation_id": sim_id, "status": "running"}

@router.get("/", response_model=list[SimulationResponse])
async def list_simulations(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Simulation).order_by(desc(Simulation.created_at)).limit(20)
    )
    return result.scalars().all()

@router.get("/{sim_id}", response_model=SimulationResponse)
async def get_simulation(sim_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Simulation).where(Simulation.id == sim_id))
    sim = result.scalar_one_or_none()
    if not sim:
        raise HTTPException(status_code=404, detail="Simulation not found")
    return sim