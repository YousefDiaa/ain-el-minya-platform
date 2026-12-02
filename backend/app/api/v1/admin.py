"""Admin Dashboard & Analytics Endpoints.

Fulfills Master Spec §12, §17 and E2E Contract F17:
- Overview KPI metrics cards
- Detailed category and citizen engagement breakdown
- Heatmap incident density coordinates
- SLA cron check trigger
- Daily analytics snapshot aggregation trigger
"""
from __future__ import annotations

from datetime import datetime, timezone
import logging
from typing import Any, Dict, List

from fastapi import APIRouter, Depends, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import require_role
from app.models.analytics import AnalyticsSnapshot
from app.models.reports import Report, ReportStatusEnum
from app.models.users import RoleEnum, User
from app.schemas.admin import (
    AdminKPIResponse,
    AnalyticsSnapshotItem,
    DashboardKPIResponse,
    HeatmapPoint,
    HeatmapResponse,
    SLACheckResponse,
    SnapshotAggregationResponse,
)
from app.services.sla_service import (
    aggregate_daily_snapshots_service,
    check_and_escalate_reports,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/admin", tags=["Admin & Analytics"])

PRIORITY_WEIGHTS = {"critical": 4, "high": 3, "medium": 2, "low": 1}


@router.get("/dashboard", response_model=DashboardKPIResponse)
async def get_admin_dashboard(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role(
        RoleEnum.AUTHORITY_OFFICER.value,
        RoleEnum.SUPERVISOR.value,
        RoleEnum.SUPER_ADMIN.value,
    )),
):
    """Get aggregated top-level overview metrics."""
    # Total reports
    total_res = await db.execute(select(func.count(Report.id)))
    total_reports = total_res.scalar_one() or 0

    # Resolved reports
    resolved_res = await db.execute(
        select(func.count(Report.id)).where(Report.status == ReportStatusEnum.RESOLVED.value)
    )
    resolved_count = resolved_res.scalar_one() or 0

    # Pending reports
    pending_res = await db.execute(
        select(func.count(Report.id)).where(Report.status.in_([
            ReportStatusEnum.SUBMITTED.value,
            ReportStatusEnum.ROUTED.value,
            ReportStatusEnum.IN_PROGRESS.value,
            ReportStatusEnum.PENDING_REVIEW.value,
            ReportStatusEnum.AI_ANALYZING.value,
        ]))
    )
    pending_count = pending_res.scalar_one() or 0

    # Escalated reports
    escalated_res = await db.execute(
        select(func.count(Report.id)).where(Report.status == ReportStatusEnum.ESCALATED.value)
    )
    escalated_count = escalated_res.scalar_one() or 0

    resolved_pct = round(resolved_count / total_reports * 100.0, 1) if total_reports > 0 else 0.0

    # Average resolution hours
    res_reports = (await db.execute(
        select(Report).where(
            Report.status == ReportStatusEnum.RESOLVED.value,
            Report.resolved_at.isnot(None),
        )
    )).scalars().all()

    hours_list = []
    for r in res_reports:
        if r.resolved_at and r.created_at:
            c_dt = r.created_at if r.created_at.tzinfo else r.created_at.replace(tzinfo=timezone.utc)
            r_dt = r.resolved_at if r.resolved_at.tzinfo else r.resolved_at.replace(tzinfo=timezone.utc)
            hours_list.append((r_dt - c_dt).total_seconds() / 3600.0)

    avg_hours = round(sum(hours_list) / len(hours_list), 1) if hours_list else 0.0

    conf_res = await db.execute(
        select(func.avg(Report.ai_confidence)).where(Report.ai_confidence.isnot(None))
    )
    avg_conf = conf_res.scalar_one_or_none()
    ai_accuracy = round(float(avg_conf) * 100.0, 1) if avg_conf is not None else 0.0

    return DashboardKPIResponse(
        total_reports=total_reports,
        resolved_count=resolved_count,
        resolved_percentage=resolved_pct,
        pending_count=pending_count,
        escalated_count=escalated_count,
        avg_resolution_hours=avg_hours,
        ai_accuracy=ai_accuracy,
    )


@router.get("/kpis", response_model=AdminKPIResponse)
@router.get("/analytics/kpis", response_model=AdminKPIResponse)
async def get_admin_kpis(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role(
        RoleEnum.AUTHORITY_OFFICER.value,
        RoleEnum.SUPERVISOR.value,
        RoleEnum.SUPER_ADMIN.value,
    )),
):
    """Detailed category breakdown and citizen involvement stats."""
    # Category counts
    cat_res = await db.execute(
        select(Report.category, func.count(Report.id)).group_by(Report.category)
    )
    cat_counts = {c or "other": count for c, count in cat_res.all()}

    # Registered citizens (live count)
    cit_res = await db.execute(
        select(func.count(User.id)).where(User.role == RoleEnum.CITIZEN.value)
    )
    citizens_count = cit_res.scalar_one() or 0

    # Total upvotes
    upv_res = await db.execute(
        select(func.coalesce(func.sum(Report.upvote_count), 0))
    )
    total_upvotes = upv_res.scalar_one() or 0

    # Calculate actual SLA compliance rate
    sla_res = await db.execute(
        select(func.count(Report.id)).where(
            Report.status == ReportStatusEnum.RESOLVED.value,
            Report.resolved_at <= Report.sla_deadline,
        )
    )
    on_time = sla_res.scalar_one() or 0
    resolved_res = await db.execute(
        select(func.count(Report.id)).where(Report.status == ReportStatusEnum.RESOLVED.value)
    )
    total_res_cnt = resolved_res.scalar_one() or 0
    compliance_rate = round((on_time / total_res_cnt) * 100.0, 1) if total_res_cnt > 0 else 0.0

    return AdminKPIResponse(
        category_breakdown=cat_counts,
        registered_citizens=citizens_count,
        total_upvotes=total_upvotes,
        sla_compliance_rate=compliance_rate,
    )


@router.get("/heatmap", response_model=HeatmapResponse)
@router.get("/analytics/heatmap", response_model=HeatmapResponse)
async def get_admin_heatmap(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role(
        RoleEnum.AUTHORITY_OFFICER.value,
        RoleEnum.SUPERVISOR.value,
        RoleEnum.SUPER_ADMIN.value,
    )),
):
    """Weighted incident coordinates for admin Leaflet heatmap overlay."""
    query = select(Report).where(
        Report.status.notin_([ReportStatusEnum.REJECTED.value, ReportStatusEnum.DUPLICATE.value])
    )
    reports = (await db.execute(query)).scalars().all()

    points = []
    for r in reports:
        p_weight = PRIORITY_WEIGHTS.get((r.ai_priority or "medium").lower(), 2)
        weight = float(p_weight + min(r.upvote_count or 0, 5))
        points.append(HeatmapPoint(
            lat=r.lat,
            lng=r.lng,
            weight=weight,
            category=r.category or "other",
        ))

    return HeatmapResponse(points=points)


@router.post("/run-sla-check", response_model=SLACheckResponse)
async def trigger_sla_check(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role(
        RoleEnum.AUTHORITY_OFFICER.value,
        RoleEnum.SUPERVISOR.value,
        RoleEnum.SUPER_ADMIN.value,
    )),
):
    """Manual trigger / test hook for 30-minute SLA cron check."""
    res = await check_and_escalate_reports(db)
    return SLACheckResponse(**res)


@router.post("/run-analytics-snapshot", response_model=SnapshotAggregationResponse)
async def trigger_analytics_snapshot(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role(
        RoleEnum.SUPERVISOR.value,
        RoleEnum.SUPER_ADMIN.value,
    )),
):
    """Trigger daily snapshot aggregation."""
    res = await aggregate_daily_snapshots_service(db)
    return SnapshotAggregationResponse(**res)


@router.get("/analytics/snapshots", response_model=List[AnalyticsSnapshotItem])
async def get_analytics_snapshots(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role(
        RoleEnum.AUTHORITY_OFFICER.value,
        RoleEnum.SUPERVISOR.value,
        RoleEnum.SUPER_ADMIN.value,
    )),
):
    """List historical analytics snapshots."""
    result = await db.execute(
        select(AnalyticsSnapshot).order_by(AnalyticsSnapshot.snapshot_date.desc())
    )
    snapshots = result.scalars().all()
    return [AnalyticsSnapshotItem.model_validate(s) for s in snapshots]
