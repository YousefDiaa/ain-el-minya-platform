"""Duplicate Incident Detection Service.

Fulfills Master Spec §4.2, §4.3 and E2E Contract F15:
- 100-meter radius distance check
- 72-hour sliding window
- Category matching
- Filters out already resolved, rejected, or duplicate incidents
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import logging
from typing import Optional
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.reports import Report, ReportStatusEnum
from app.services.geo_service import haversine_distance_meters

logger = logging.getLogger(__name__)


async def find_nearby_duplicate(
    db: AsyncSession,
    lat: float,
    lng: float,
    category: str,
    radius_meters: float = 100.05,
    time_window_hours: int = 72,
    exclude_report_id: Optional[uuid.UUID] = None,
) -> Optional[Report]:
    """
    Search for existing active reports within radius_meters and time_window_hours
    matching the specified category.
    """
    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(hours=time_window_hours)

    query = select(Report).where(
        Report.category == category,
        Report.status.notin_([
            ReportStatusEnum.RESOLVED.value,
            ReportStatusEnum.REJECTED.value,
            ReportStatusEnum.DUPLICATE.value,
        ]),
        Report.created_at >= cutoff,
    )

    if exclude_report_id is not None:
        query = query.where(Report.id != exclude_report_id)

    # Sort oldest first to link duplicate to original first report
    query = query.order_by(Report.created_at.asc())

    result = await db.execute(query)
    candidates = result.scalars().all()

    for candidate in candidates:
        dist = haversine_distance_meters(lat, lng, candidate.lat, candidate.lng)
        if dist <= radius_meters:
            logger.info(
                "Duplicate match found: Report %s matches candidate %s at distance %.2fm",
                exclude_report_id, candidate.id, dist,
            )
            return candidate

    return None
