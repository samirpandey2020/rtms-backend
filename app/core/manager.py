import json
from fastapi import WebSocket
from typing import Dict, List
from app.core.logger import logger
from app.core.redis import redis_client

class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, List[WebSocket]] = {}

    async def connect(self, user_id: str, websocket: WebSocket):
        """Accepts the socket and adds it to the registry."""
        await websocket.accept()
        if user_id not in self.active_connections:
            self.active_connections[user_id] = []
        self.active_connections[user_id].append(websocket)
        logger.info(f"User {user_id} connected locally. Total local users: {len(self.active_connections)}")

    def disconnect(self, user_id: str, websocket: WebSocket):
        """Removes the socket from the registry when the user leaves."""
        if user_id in self.active_connections:
            self.active_connections[user_id].remove(websocket)
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]

    async def send_personal_message(self, message: dict, user_id: str):
        """Pushes a JSON message to all active sockets for a specific user on THIS instance."""
        if user_id in self.active_connections:
            for connection in self.active_connections[user_id]:
                await connection.send_json(message)

    async def redis_listener(self):
        """
        Background task that listens to Redis for notification events 
        and delivers them to locally connected users.
        """
        pubsub = await redis_client.subscribe("notifications")
        logger.info("ConnectionManager listening for Redis notifications...")
        try:
            async for message in pubsub.listen():
                if message["type"] == "message":
                    data = json.loads(message["data"])
                    target_user_id = data.get("user_id")
                    
                    # Only process if the user is connected to THIS instance
                    if target_user_id in self.active_connections:
                        logger.debug(f"Relaying Redis message to local user {target_user_id}")
                        await self.send_personal_message(data, target_user_id)
        except Exception as e:
            logger.error(f"Error in Redis listener: {e}")
        finally:
            await pubsub.unsubscribe("notifications")

manager = ConnectionManager()