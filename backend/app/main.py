from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1 import (
    auth,
    events,
    ws,
    simulation,
    alerts,
    telemetry,
)

from app.db.base import engine, Base

app = FastAPI(
    title="Adaptive Cyber Range API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API Routes
app.include_router(auth.router, prefix="/api/v1")
app.include_router(events.router, prefix="/api/v1")
app.include_router(simulation.router, prefix="/api/v1")
app.include_router(alerts.router, prefix="/api/v1")
app.include_router(telemetry.router, prefix="/api/v1")

# WebSocket Routes
app.include_router(ws.router)


@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "service": "adaptive-cyber-range"
    }