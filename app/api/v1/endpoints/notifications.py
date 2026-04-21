from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.notification import NotificationCreate, NotificationRead
from app.services import notification_service


router = APIRouter()

@router.post("/", response_model=NotificationRead)
async def create_notification(
    notification_in: NotificationCreate,
    db: AsyncSession = Depends(get_db)
):
    return await notification_service.create_notification(db, notification_in)

@router.get("/{user_id}", response_model=List[NotificationRead])
async def get_notifications(
    user_id: str,
    db: AsyncSession = Depends(get_db)
):
    return await notification_service.get_user_notifications(db, user_id)
