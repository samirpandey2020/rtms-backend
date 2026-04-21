from app.core.logger import logger

from fastapi import FastAPI
from contextlib import asynccontextmanager

from app.db.session import engine
from app.models.notification import Base
from app.api.router import api_router
from app.core.config import settings
from app.core.redis import redis_client
from app.core.manager import manager
import asyncio

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 1. Database initialization
    logger.info("Starting up: Initializing database...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # 2. Redis initialization (Optional)
    if settings.USE_REDIS:
        logger.info("Starting up: Connecting to Redis...")
        await redis_client.connect()
        
        # 3. Start Redis Listener background task
        logger.info("Starting up: Starting Redis listener...")
        asyncio.create_task(manager.redis_listener())
    else:
        logger.info("Starting up: Redis is disabled (Standalone mode)")
    
    yield
    
    # Shutdown
    if settings.USE_REDIS:
        logger.info("Shutting down: Closing Redis connection...")
        await redis_client.disconnect()

app = FastAPI(
    title=settings.PROJECT_NAME,
    lifespan=lifespan
)

app.include_router(api_router)

@app.get("/health")
async def root():
    return {"status": "ok", "message": "rtns-backend  Service is running"}