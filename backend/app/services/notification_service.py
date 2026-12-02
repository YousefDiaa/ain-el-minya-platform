"""Notification Helper Service."""
from __future__ import annotations

import logging
from typing import Optional, Union
import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.notifications import Notification

logger = logging.getLogger(__name__)


async def create_notification(
    db: AsyncSession,
    user_id: Union[str, uuid.UUID],
    report_id: Optional[Union[str, uuid.UUID]],
    notification_type: str,
    title_ar: Optional[str] = None,
    title_en: Optional[str] = None,
    body_ar: Optional[str] = None,
    body_en: Optional[str] = None,
) -> Notification:
    """Create and persist an in-app notification record."""
    uid = uuid.UUID(str(user_id)) if isinstance(user_id, str) else user_id
    rid = uuid.UUID(str(report_id)) if isinstance(report_id, str) and report_id else (report_id if isinstance(report_id, uuid.UUID) else None)

    notification = Notification(
        id=uuid.uuid4(),
        user_id=uid,
        report_id=rid,
        type=notification_type,
        title_ar=title_ar,
        title_en=title_en,
        body_ar=body_ar,
        body_en=body_en,
        is_read=False,
    )
    db.add(notification)
    return notification
