import asyncio
import json
import logging
import time

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

logger = logging.getLogger(__name__)

router = APIRouter()

MAX_CONNECTIONS = 10

_connections: list[WebSocket] = []

@router.websocket("/ws/sim")
async def websocket_endpoint(websocket: WebSocket):
    if len(_connections) >= MAX_CONNECTIONS:
        await websocket.accept()
        await websocket.close(code=4008, reason="Too Many Connections")
        return
    
    await websocket.accept()
    _connections.append(websocket)
    
    await websocket.send_json({
        "type": "snapshot",
        "tick": 0,
        "assets": [],
        "contacts": [],
        "alerts": []
    })
    
    try:
        while True:
            data = await websocket.receive_text()
            pass
    except WebSocketDisconnect:
        _connections.remove(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        if websocket in _connections:
            _connections.remove(websocket)

async def broadcast_tick(tick: int, assets: list[dict], contacts: list[dict] | None = None, alerts: list[dict] | None = None) -> None:
    message = {
        "type": "tick",
        "tick": tick,
        "assets": assets,
        "contacts": contacts or [],
        "alerts": alerts or []
    }
    
    dead_connections = []
    for connection in _connections:
        try:
            await connection.send_json(message)
        except Exception:
            dead_connections.append(connection)
            
    for connection in dead_connections:
        if connection in _connections:
            _connections.remove(connection)
