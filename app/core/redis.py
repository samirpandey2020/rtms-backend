import json
import redis.asyncio as redis
from app.core.config import settings
from app.core.logger import logger

class RedisClient:
    def __init__(self):
        self.redis_url = settings.REDIS_URL
        self.client = None

    async def connect(self):
        """Initializes the Redis connection pool."""
        if not self.client:
            self.client = redis.from_url(self.redis_url, decode_responses=True)
            logger.info(f"Connected to Redis at {self.redis_url}")

    async def disconnect(self):
        """Closes the Redis connection pool."""
        if self.client:
            await self.client.close()
            logger.info("Disconnected from Redis")

    async def publish(self, channel: str, message: dict):
        """Publishes a JSON message to a specific channel."""
        if not self.client:
            await self.connect()
        await self.client.publish(channel, json.dumps(message))

    async def subscribe(self, channel: str):
        """Returns a pubsub object subscribed to a specific channel."""
        if not self.client:
            await self.connect()
        pubsub = self.client.pubsub()
        await pubsub.subscribe(channel)
        return pubsub

    async def get(self, key: str):
        """Gets a value from Redis."""
        if not self.client:
            await self.connect()
        return await self.client.get(key)

    async def set(self, key: str, value: str, expire: int = 300):
        """Sets a value in Redis with an optional expiration (default 5m)."""
        if not self.client:
            await self.connect()
        await self.client.set(key, value, ex=expire)

    async def delete(self, key: str):
        """Deletes a key from Redis."""
        if not self.client:
            await self.connect()
        await self.client.delete(key)

redis_client = RedisClient()
