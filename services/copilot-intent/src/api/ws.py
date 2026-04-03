import logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

logger = logging.getLogger(__name__)

router = APIRouter()

MAX_CONNECTIONS = 10

_connections: list[WebSocket] = []


@router.websocket("/ws/explanations")
async def websocket_endpoint(websocket: WebSocket):
    if len(_connections) >= MAX_CONNECTIONS:
        await websocket.accept()
        await websocket.close(code=4008, reason="Too Many Connections")
        return

    await websocket.accept()
    _connections.append(websocket)

    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        _connections.remove(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        if websocket in _connections:
            _connections.remove(websocket)


async def broadcast_explanation(explanation: dict) -> None:
    dead = []
    for conn in _connections:
        try:
            await conn.send_json(explanation)
        except Exception:
            dead.append(conn)
    for conn in dead:
        if conn in _connections:
            _connections.remove(conn)
