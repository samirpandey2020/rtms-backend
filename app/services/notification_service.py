from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.models.notification import Notification
from app.schemas.notification import NotificationCreate, NotificationRead
from app.core.logger import logger
from app.core.redis import redis_client
from app.core.manager import manager
from app.core.config import settings
from typing import List
import json

CACHE_KEY_PREFIX = "notifications_cache:"

async def create_notification(db: AsyncSession, notification_in: NotificationCreate) -> Notification:
    # Store in Database
    new_notification = Notification(
        user_id=notification_in.user_id,
        message=notification_in.message
    )
    db.add(new_notification)
    await db.commit()
    await db.refresh(new_notification)
    logger.info(f"Notification stored for user {notification_in.user_id} (ID: {new_notification.id})")
    
    # Invalidate cache if Redis is enabled
    if settings.USE_REDIS:
        cache_key = f"{CACHE_KEY_PREFIX}{notification_in.user_id}"
        await redis_client.delete(cache_key)
        logger.debug(f"Invalidated cache for user {notification_in.user_id}")
    
    # Delivery logic
    payload = {
        "id": new_notification.id,
        "user_id": new_notification.user_id,
        "message": new_notification.message,
        "created_at": new_notification.created_at.isoformat()
    }
    
    if settings.USE_REDIS:
        await redis_client.publish("notifications", payload)
    else:
        await manager.send_personal_message(payload, new_notification.user_id)
    
    return new_notification

async def get_user_notifications(db: AsyncSession, user_id: str) -> List[Notification]:
    cache_key = f"{CACHE_KEY_PREFIX}{user_id}"
    
    if settings.USE_REDIS:
        cached_data = await redis_client.get(cache_key)
        if cached_data:
            logger.info(f"Cache hit for user {user_id}")
            notifications_list = json.loads(cached_data)
            return notifications_list

    logger.info(f"Cache miss for user {user_id}. Fetching from DB.")
    result = await db.execute(
        select(Notification)
        .where(Notification.user_id == user_id)
        .order_by(Notification.created_at.desc())
    )
    notifications = result.scalars().all()
    
    if settings.USE_REDIS and notifications:
        serialized_data = [
            NotificationRead.model_validate(n).model_dump(mode='json') 
            for n in notifications
        ]
        await redis_client.set(cache_key, json.dumps(serialized_data), expire=300)
        logger.debug(f"Cached {len(notifications)} notifications for user {user_id}")
        
    return notifications
