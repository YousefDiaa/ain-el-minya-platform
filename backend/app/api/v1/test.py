"""Test hooks for resetting database state and SLA time-travel in test environments."""
from datetime import timedelta
import logging
import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.seed import seed_data
from app.models.analytics import AnalyticsSnapshot
from app.models.history import ReportStatusHistory
from app.models.notifications import Notification
from app.models.reports import Report
from app.models.upvotes import ReportUpvote
from app.schemas.admin import TimeTravelRequest

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/test", tags=["Test Hooks"])


@router.post("/time-travel")
async def test_time_travel(payload: TimeTravelRequest, db: AsyncSession = Depends(get_db)):
    """Artificially rewind report creation and escalation timestamps for deterministic SLA testing."""
    try:
        report_uuid = uuid.UUID(payload.report_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invalid report UUID")

    report = (await db.execute(select(Report).where(Report.id == report_uuid))).scalar_one_or_none()
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found")

    offset = timedelta(hours=payload.hours_ago)
    report.created_at = report.created_at - offset
    if report.escalated_at:
        report.escalated_at = report.escalated_at - offset

    await db.commit()
    await db.refresh(report)

    return {
        "message": "Time travel applied",
        "report_id": payload.report_id,
        "hours_rewound": payload.hours_ago,
        "new_created_at": report.created_at.isoformat(),
    }


@router.post("/reset")
async def test_reset_state(db: AsyncSession = Depends(get_db)):
    """Reset reports and notifications for deterministic isolation between tests."""
    await db.execute(delete(ReportUpvote))
    await db.execute(delete(ReportStatusHistory))
    await db.execute(delete(Notification))
    await db.execute(delete(AnalyticsSnapshot))
    await db.execute(delete(Report))
    await seed_data(db)
    await db.commit()
    return {"status": "reset_complete"}
