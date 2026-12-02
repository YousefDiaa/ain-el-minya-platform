"""arq Async Worker Job Definitions.

Fulfills Master Spec §7, §8.1, §9, §11:
- analyze_report_job: Gemini Vision analysis, duplicate check, SLA deadline calculation, routing, and notification
- run_sla_check_job: 30-minute cron check for SLA warnings, Level 1 escalation, and Level 2 official complaints
- aggregate_daily_snapshots_job: 00:00 UTC daily KPI analytics snapshot aggregation
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import logging
from typing import Any, Dict, Optional
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.core.database import async_session_maker
from app.models.authorities import Authority
from app.models.history import ReportStatusHistory
from app.models.notifications import Notification, NotificationTypeEnum
from app.models.reports import Report, ReportStatusEnum
from app.services.ai_service import PRIORITY_SLA_HOURS, get_ai_service
from app.services.duplicate_service import find_nearby_duplicate
from app.services.notification_service import create_notification
from app.services.sla_service import (
    aggregate_daily_snapshots_service,
    calculate_sla_deadline,
    check_and_escalate_reports,
)
from app.services.storage_service import get_storage_service

logger = logging.getLogger(__name__)


async def analyze_report_job(ctx: Dict[str, Any], report_id: str) -> Dict[str, Any]:
    """Background worker job to run AI vision analysis, duplicate check, and routing."""
    sessionmaker: async_sessionmaker[AsyncSession] = ctx.get("sessionmaker") or async_session_maker
    ai_service = ctx.get("ai_service") or get_ai_service()
    storage_service = ctx.get("storage_service") or get_storage_service()

    async with sessionmaker() as db:
        try:
            report_uuid = uuid.UUID(str(report_id))
        except ValueError:
            return {"status": "error", "message": "Invalid report_id"}

        query = select(Report).where(Report.id == report_uuid)
        result = await db.execute(query)
        report = result.scalar_one_or_none()

        if not report:
            logger.error("analyze_report_job: Report %s not found", report_id)
            return {"status": "error", "message": "Report not found"}

        now = datetime.now(timezone.utc)

        # 1. Update status to ai_analyzing
        old_status = report.status
        report.status = ReportStatusEnum.AI_ANALYZING.value
        db.add(ReportStatusHistory(
            id=uuid.uuid4(),
            report_id=report.id,
            old_status=old_status,
            new_status=ReportStatusEnum.AI_ANALYZING.value,
            note="بدء تحليل محتوى البلاغ عبر نموذج الذكاء الاصطناعي",
        ))
        await db.commit()

        # 2. Fetch photo bytes and run AI analysis
        photo_bytes = None
        try:
            photo_bytes = await storage_service.get_file_bytes(report.photo_url)
        except Exception as e:
            logger.warning("Could not read photo bytes for %s: %s", report.id, e)

        ai_res = await ai_service.analyze_report(
            description=report.description,
            category_hint=report.category,
            photo_bytes=photo_bytes,
        )

        final_category = ai_res.category or report.category
        priority = ai_res.priority
        sla_deadline = calculate_sla_deadline(priority, created_at=report.created_at or now)

        # 3. Duplicate check (within 100m, same category, 72h window)
        matched_dupe = await find_nearby_duplicate(
            db=db,
            lat=report.lat,
            lng=report.lng,
            category=final_category,
            radius_meters=100.05,
            time_window_hours=72,
            exclude_report_id=report.id,
        )

        # 4. Authority lookup
        auth_query = select(Authority).where(Authority.category == final_category)
        auth_result = await db.execute(auth_query)
        authority = auth_result.scalars().first()

        # 5. Populate AI fields
        report.ai_category = final_category
        report.ai_confidence = ai_res.confidence
        report.ai_priority = priority
        report.ai_tags = ai_res.tags
        report.ai_description_ar = ai_res.description_ar
        report.ai_description_en = ai_res.description_en
        report.ai_analysis_raw = ai_res.raw_response
        report.ai_verified = True
        report.needs_human_review = ai_res.needs_human_review
        report.sla_deadline = sla_deadline
        if authority:
            report.authority_id = authority.id

        # 6. Status Determination & Notifications
        if matched_dupe:
            report.duplicate_of = matched_dupe.id
            report.status = ReportStatusEnum.DUPLICATE.value
            db.add(ReportStatusHistory(
                id=uuid.uuid4(),
                report_id=report.id,
                old_status=ReportStatusEnum.AI_ANALYZING.value,
                new_status=ReportStatusEnum.DUPLICATE.value,
                note=f"تم تصنيف البلاغ كمكرر عن البلاغ رقم {matched_dupe.report_number}",
            ))
            if report.citizen_id:
                await create_notification(
                    db=db,
                    user_id=report.citizen_id,
                    report_id=report.id,
                    notification_type=NotificationTypeEnum.STATUS_UPDATE.value,
                    title_ar="بلاغ مكرر",
                    title_en="Duplicate Report",
                    body_ar=f"تم رصد بلاغ مطابق سابق برقم {matched_dupe.report_number} في نفس الموقع وتم ربط بلاغك به.",
                    body_en=f"A matching report {matched_dupe.report_number} exists for this incident.",
                )
        elif ai_res.needs_human_review:
            report.status = ReportStatusEnum.PENDING_REVIEW.value
            db.add(ReportStatusHistory(
                id=uuid.uuid4(),
                report_id=report.id,
                old_status=ReportStatusEnum.AI_ANALYZING.value,
                new_status=ReportStatusEnum.PENDING_REVIEW.value,
                note="تم تحويل البلاغ للمراجعة البشرية بواسطة المشرفين",
            ))
        else:
            report.status = ReportStatusEnum.ROUTED.value
            db.add(ReportStatusHistory(
                id=uuid.uuid4(),
                report_id=report.id,
                old_status=ReportStatusEnum.AI_ANALYZING.value,
                new_status=ReportStatusEnum.ROUTED.value,
                note=f"تم فحص البلاغ وتوجيهه إلى {authority.name_ar if authority else 'الجهة المختصة'}",
            ))
            if report.citizen_id:
                auth_name = authority.name_ar if authority else "الجهة المختصة"
                await create_notification(
                    db=db,
                    user_id=report.citizen_id,
                    report_id=report.id,
                    notification_type=NotificationTypeEnum.STATUS_UPDATE.value,
                    title_ar=f"تحديث في حالة بلاغك ({report.report_number})",
                    title_en=f"Status Update for Report ({report.report_number})",
                    body_ar=f"تم تغيير حالة البلاغ إلى 'routed' وتوجيهه إلى {auth_name}",
                    body_en="Report status changed to 'routed'",
                )

        await db.commit()
        await db.refresh(report)

        return {
            "status": "success",
            "report_id": str(report.id),
            "final_status": report.status,
            "ai_category": report.ai_category,
            "ai_priority": report.ai_priority,
            "duplicate_of": str(report.duplicate_of) if report.duplicate_of else None,
        }


async def run_sla_check_job(ctx: Dict[str, Any]) -> Dict[str, Any]:
    """30-minute cron check for SLA warnings (75%), Level 1 escalation, and Level 2 official complaints."""
    sessionmaker: async_sessionmaker[AsyncSession] = ctx.get("sessionmaker") or async_session_maker
    async with sessionmaker() as session:
        return await check_and_escalate_reports(session)


async def aggregate_daily_snapshots_job(ctx: Dict[str, Any]) -> Dict[str, Any]:
    """Daily midnight cron job aggregating analytics by district and category."""
    sessionmaker: async_sessionmaker[AsyncSession] = ctx.get("sessionmaker") or async_session_maker
    async with sessionmaker() as session:
        return await aggregate_daily_snapshots_service(session)
