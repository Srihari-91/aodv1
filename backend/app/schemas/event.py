from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Any
import uuid

class EventIngest(BaseModel):
    event_type: str
    source_ip: Optional[str] = None
    dest_ip: Optional[str] = None
    source_port: Optional[int] = None
    dest_port: Optional[int] = None
    user_id: Optional[str] = None
    severity: str = "info"
    payload: dict[str, Any] = {}
    simulation_id: Optional[str] = None
    timestamp: Optional[datetime] = None

class EventResponse(BaseModel):
    id: str
    event_type: str
    source_ip: Optional[str]
    dest_ip: Optional[str]
    source_port: Optional[int]
    dest_port: Optional[int]
    severity: str
    payload: dict
    simulation_id: Optional[str]
    timestamp: datetime
    ingested_at: datetime

    class Config:
        from_attributes = True