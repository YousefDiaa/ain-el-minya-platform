"""Notification Pydantic schemas."""
from datetime import datetime
from typing import Optional
import uuid
from pydantic import BaseModel, ConfigDict


class NotificationResponse(BaseModel):
    """Schema for user notifications."""
    id: uuid.UUID
    user_id: uuid.UUID
    report_id: Optional[uuid.UUID] = None
    type: str
    title_ar: Optional[str] = None
    title_en: Optional[str] = None
    body_ar: Optional[str] = None
    body_en: Optional[str] = None
    is_read: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class NotificationReadResponse(BaseModel):
    """Response when marking a notification as read."""
    message: str
    id: str
