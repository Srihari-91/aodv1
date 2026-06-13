import uuid
from datetime import datetime
from sqlalchemy import String, DateTime, JSON, Text
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base

class Event(Base):
    __tablename__ = "events"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    event_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    source_ip: Mapped[str | None] = mapped_column(String(50), nullable=True, index=True)
    dest_ip: Mapped[str | None] = mapped_column(String(50), nullable=True)
    source_port: Mapped[int | None] = mapped_column(nullable=True)
    dest_port: Mapped[int | None] = mapped_column(nullable=True)
    user_id: Mapped[str | None] = mapped_column(String, nullable=True)
    severity: Mapped[str] = mapped_column(String(20), default="info")
    payload: Mapped[dict] = mapped_column(JSON, default=dict)
    simulation_id: Mapped[str | None] = mapped_column(String, nullable=True)
    # NEW — distinguishes real telemetry from synthetic events
    source: Mapped[str] = mapped_column(String(50), default="synthetic")
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)
    ingested_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)