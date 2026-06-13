from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime

class SimulationLaunch(BaseModel):
    sim_type: str
    config: dict[str, Any] = {}

class SimulationResponse(BaseModel):
    id: str
    sim_type: str
    config: dict
    status: str
    launched_by: Optional[str]
    started_at: Optional[datetime]
    ended_at: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True