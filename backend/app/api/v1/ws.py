from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.core.redis_client import get_redis
import asyncio
import json

router = APIRouter(tags=["websocket"])

@router.websocket("/ws/events")
async def events_ws(websocket: WebSocket):
    await websocket.accept()
    r = await get_redis()
    last_id = "$"
    try:
        while True:
            messages = await r.xread({"events:stream": last_id}, count=10, block=500)
            if messages:
                for _, entries in messages:
                    for msg_id, data in entries:
                        print("WS EVENT:", data)
                        last_id = msg_id
                        await websocket.send_text(
                            json.dumps({"stream": "events", **data})
                        )
            await asyncio.sleep(0.1)
    except WebSocketDisconnect:
        pass

@router.websocket("/ws/alerts")
async def alerts_ws(websocket: WebSocket):
    await websocket.accept()
    r = await get_redis()
    last_id = "$"
    try:
        while True:
            messages = await r.xread({"alerts:stream": last_id}, count=10, block=500)
            if messages:
                for _, entries in messages:
                    for msg_id, data in entries:
                        print("WS ALERT:", data)
                        last_id = msg_id
                        await websocket.send_text(
                            json.dumps({"stream": "alerts", **data})
                        )
            await asyncio.sleep(0.1)
    except WebSocketDisconnect:
        pass