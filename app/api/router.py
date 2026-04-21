from fastapi import APIRouter
from app.api.v1.endpoints import notifications, websocket

api_router = APIRouter()

# REST API routes
api_router.include_router(notifications.router, prefix="/notifications", tags=["notifications"])

# WebSocket routes
api_router.include_router(websocket.router, prefix="/ws", tags=["websocket"])
