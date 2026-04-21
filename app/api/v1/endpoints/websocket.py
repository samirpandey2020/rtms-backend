from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.core.manager import manager
from app.core.logger import logger

router = APIRouter()

@router.websocket("/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str):
    await manager.connect(user_id, websocket)
    logger.info(f"User {user_id} connected. Active connections for user: {len(manager.active_connections.get(user_id, []))}")
    try:
        while True:
            data = await websocket.receive_text()
            logger.debug(f"Received message from {user_id}: {data}")
    except WebSocketDisconnect:
        manager.disconnect(user_id, websocket)
        logger.info(f"User {user_id} disconnected.")
    except Exception as e:
        logger.error(f"Error in WebSocket for user {user_id}: {e}")
        manager.disconnect(user_id, websocket)
