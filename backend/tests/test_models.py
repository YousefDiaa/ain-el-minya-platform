"""Tests for SQLAlchemy Database Models, Constraints, and Relationships."""
from datetime import date, datetime, timezone
import uuid
import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import (
    AnalyticsSnapshot,
    Authority,
    Notification,
    NotificationTypeEnum,
    OtpToken,
    PriorityEnum,
    Report,
    ReportCategory,
    ReportStatusEnum,
    ReportStatusHistory,
    ReportUpvote,
    RoleEnum,
    User,
)
from app.services.report_number_service import generate_report_number


@pytest.mark.asyncio
async def test_models_persistence_and_relationships(db_session: AsyncSession):
    """Test creating and linking all core domain entities."""
    # 1. Create Citizen User
    citizen = User(
        id=uuid.uuid4(),
        phone="+201011223344",
        name_ar="علي حسن",
        name_en="Ali Hassan",
        role=RoleEnum.CITIZEN.value,
        is_verified=True,
    )
    db_session.add(citizen)
    await db_session.flush()

    # 2. Create Authority
    authority = Authority(
        id=uuid.uuid4(),
        name_ar="جهاز النظافة والتجميل",
        name_en="Cleanliness Agency",
        category="garbage",
        district="المنيا",
        sla_hours=48,
    )
    db_session.add(authority)
    await db_session.flush()

    # 3. Create Report Category
    category = ReportCategory(
        id=uuid.uuid4(),
        key="garbage_test",
        label_ar="قمامة",
        label_en="Garbage",
        icon="🗑️",
        sla_hours=48,
    )
    db_session.add(category)
    await db_session.flush()

    # 4. Generate Sequential Report Number
    rep_num = await generate_report_number(db_session, year=2026)
    assert rep_num.startswith("MNY-2026-")

    # 5. Create Report
    report = Report(
        id=uuid.uuid4(),
        report_number=rep_num,
        citizen_id=citizen.id,
        description="تراكم قمامة كبير في شارع كورنيش النيل",
        category="garbage",
        photo_url="https://minio:9000/reports/test.jpg",
        photo_signature="test_signature_hex",
        photo_metadata={"lat": 28.11, "lng": 30.75},
        location="POINT(30.75 28.11)",
        lat=28.11,
        lng=30.75,
        address="شارع كورنيش النيل، المنيا",
        district="المنيا",
        authority_id=authority.id,
        status=ReportStatusEnum.SUBMITTED.value,
        ai_priority=PriorityEnum.HIGH.value,
        upvote_count=1,
    )
    db_session.add(report)
    await db_session.flush()

    # 6. Create Report Status History
    history = ReportStatusHistory(
        id=uuid.uuid4(),
        report_id=report.id,
        old_status=None,
        new_status=ReportStatusEnum.SUBMITTED.value,
        changed_by=citizen.id,
        note="Report submitted by citizen",
    )
    db_session.add(history)

    # 7. Create Upvote (Composite PK)
    upvote = ReportUpvote(
        report_id=report.id,
        citizen_id=citizen.id,
    )
    db_session.add(upvote)

    # 8. Create Notification
    notif = Notification(
        id=uuid.uuid4(),
        user_id=citizen.id,
        report_id=report.id,
        type=NotificationTypeEnum.CONFIRMATION.value,
        title_ar="تم استلام بلاغك",
        title_en="Report Received",
        body_ar="تم تسجيل بلاغك بنجاح برقم " + rep_num,
        body_en="Your report was registered successfully",
        is_read=False,
    )
    db_session.add(notif)

    # 9. Create Analytics Snapshot
    snapshot = AnalyticsSnapshot(
        id=uuid.uuid4(),
        snapshot_date=date(2026, 11, 19),
        district="المنيا",
        category="garbage",
        total_reports=1,
        resolved_reports=0,
        escalated_reports=0,
        avg_resolution_hours=0.0,
        citizen_satisfaction=5.0,
    )
    db_session.add(snapshot)
    await db_session.commit()

    # Verify relationships via queries
    res = await db_session.execute(select(Report).where(Report.id == report.id))
    fetched_report = res.scalar_one()
    assert fetched_report.citizen_id == citizen.id
    assert fetched_report.authority_id == authority.id
    assert fetched_report.report_number == rep_num

    # Verify duplicate upvote fails composite PK constraint
    db_session.expunge(upvote)
    duplicate_upvote = ReportUpvote(
        report_id=report.id,
        citizen_id=citizen.id,
    )
    db_session.add(duplicate_upvote)
    with pytest.raises(IntegrityError):
        await db_session.commit()
    await db_session.rollback()


@pytest.mark.asyncio
async def test_sequential_report_number_increment(db_session: AsyncSession):
    """Test that subsequent calls to generate_report_number properly increment sequence."""
    n1 = await generate_report_number(db_session, year=2026)
    # Save a report with n1
    r1 = Report(
        id=uuid.uuid4(),
        report_number=n1,
        description="Issue 1 description",
        photo_url="http://test.com/1.jpg",
        photo_signature="sig1",
        lat=28.1,
        lng=30.7,
    )
    db_session.add(r1)
    await db_session.commit()

    n2 = await generate_report_number(db_session, year=2026)
    seq1 = int(n1.split("-")[-1])
    seq2 = int(n2.split("-")[-1])
    assert seq2 == seq1 + 1
