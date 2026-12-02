"""Unit and Integration tests for SLA Engine, warnings, and escalations."""
from datetime import datetime, timedelta, timezone
import json
import uuid
import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.notifications import Notification
from app.models.reports import Report, ReportStatusEnum
from app.models.users import User
from app.services.sla_service import calculate_sla_deadline
from app.services.watermark_service import compute_watermark_signature


def make_report_form(user: User, description: str, category: str = "water"):
    lat = 28.109885
    lng = 30.750301
    metadata = {
        "user_id": str(user.id),
        "captured_at": datetime.now(timezone.utc).isoformat(),
        "lat": str(lat),
        "lng": str(lng),
        "nonce": uuid.uuid4().hex[:16],
        "app_version": "1.0.0",
    }
    signature = compute_watermark_signature(metadata)
    files = {"photo": ("photo.jpg", b"\xff\xd8\xff\xe0\x00\x10JFIFfakeimagecontentbytes", "image/jpeg")}
    data = {
        "description": description,
        "category": category,
        "lat": lat,
        "lng": lng,
        "address": "شارع الجمهورية، المنيا",
        "district": "el_minya_city",
        "photo_metadata": json.dumps(metadata),
        "photo_signature": signature,
    }
    return files, data


def test_sla_deadline_calculation_by_priority():
    """Verify SLA deadline calculations match Master Spec §9.1."""
    base_time = datetime(2026, 1, 1, 12, 0, 0, tzinfo=timezone.utc)
    critical_dl = calculate_sla_deadline("critical", base_time)
    assert critical_dl == base_time + timedelta(hours=12)

    high_dl = calculate_sla_deadline("high", base_time)
    assert high_dl == base_time + timedelta(hours=24)

    medium_dl = calculate_sla_deadline("medium", base_time)
    assert medium_dl == base_time + timedelta(hours=72)

    low_dl = calculate_sla_deadline("low", base_time)
    assert low_dl == base_time + timedelta(hours=168)

    default_dl = calculate_sla_deadline(None, base_time)
    assert default_dl == base_time + timedelta(hours=72)


@pytest.mark.asyncio
async def test_sla_warning_threshold_75_percent(
    client: AsyncClient,
    citizen_user: User,
    citizen_headers: dict,
    officer_headers: dict,
    officer_user: User,
    db_session: AsyncSession,
):
    """Test that elapsed duration >= 75% triggers sla_warning notification and flag."""
    # Create water report (priority high = 24h SLA)
    files, data = make_report_form(citizen_user, "تسريب مياه كبير في الشارع العمومي بالمنيا", "water")
    resp = await client.post("/api/v1/reports", data=data, files=files, headers=citizen_headers)
    report_id = resp.json()["id"]

    # Rewind created_at by 19 hours (19 / 24 = 79.1% elapsed > 75%)
    tt_resp = await client.post(
        "/api/v1/test/time-travel",
        json={"report_id": report_id, "hours_ago": 19.0},
    )
    assert tt_resp.status_code == 200

    # Trigger SLA check via admin endpoint
    check_resp = await client.post("/api/v1/admin/run-sla-check", headers=officer_headers)
    assert check_resp.status_code == 200
    check_body = check_resp.json()
    assert check_body["warnings_sent"] >= 1

    # Verify report state
    rep_res = await db_session.execute(select(Report).where(Report.id == uuid.UUID(report_id)))
    report = rep_res.scalar_one()
    assert report.sla_warning_sent is True
    assert report.escalation_level == 0


@pytest.mark.asyncio
async def test_sla_breach_level_1_escalation(
    client: AsyncClient,
    citizen_user: User,
    citizen_headers: dict,
    officer_headers: dict,
    supervisor_headers: dict,
    db_session: AsyncSession,
):
    """Test that elapsed duration >= 100% auto-escalates report to Level 1."""
    # Create critical report (12h SLA)
    desc = "غرق الشارع الرئيسي بسبب انفجار ماسورة ضخمة وتهديد المنازل بالانهيار"
    files, data = make_report_form(citizen_user, desc, "water")
    resp = await client.post("/api/v1/reports", data=data, files=files, headers=citizen_headers)
    report_id = resp.json()["id"]

    # Rewind created_at by 13 hours (> 12h SLA)
    await client.post("/api/v1/test/time-travel", json={"report_id": report_id, "hours_ago": 13.0})

    # Trigger SLA check
    check_resp = await client.post("/api/v1/admin/run-sla-check", headers=officer_headers)
    assert check_resp.status_code == 200
    assert check_resp.json()["escalations_level1"] >= 1

    # Verify report escalated
    rep_res = await db_session.execute(select(Report).where(Report.id == uuid.UUID(report_id)))
    report = rep_res.scalar_one()
    assert report.status == ReportStatusEnum.ESCALATED.value
    assert report.escalation_level == 1
    assert report.escalated_at is not None


@pytest.mark.asyncio
async def test_level_2_escalation_after_48h(
    client: AsyncClient,
    citizen_user: User,
    citizen_headers: dict,
    officer_headers: dict,
    admin_headers: dict,
    db_session: AsyncSession,
):
    """Test that 48h after Level 1 escalation triggers Level 2 official complaint."""
    # Create and escalate report to Level 1
    files, data = make_report_form(citizen_user, "تسريب مياه ضخم في الشارع الرئيسي بالمنيا", "water")
    resp = await client.post("/api/v1/reports", data=data, files=files, headers=citizen_headers)
    report_id = resp.json()["id"]

    # Rewind to breach SLA (25 hours)
    await client.post("/api/v1/test/time-travel", json={"report_id": report_id, "hours_ago": 25.0})
    await client.post("/api/v1/admin/run-sla-check", headers=officer_headers)

    # Now rewind escalated_at by 49 hours (> 48h past Level 1)
    rep_res = await db_session.execute(select(Report).where(Report.id == uuid.UUID(report_id)))
    report = rep_res.scalar_one()
    assert report.escalation_level == 1
    report.escalated_at = report.escalated_at - timedelta(hours=49)
    await db_session.commit()

    # Trigger SLA check
    check_resp = await client.post("/api/v1/admin/run-sla-check", headers=officer_headers)
    assert check_resp.status_code == 200
    assert check_resp.json()["escalations_level2"] >= 1

    await db_session.refresh(report)
    assert report.escalation_level == 2


@pytest.mark.asyncio
async def test_resolved_or_rejected_reports_ignored_by_sla(
    client: AsyncClient,
    citizen_user: User,
    citizen_headers: dict,
    officer_headers: dict,
    db_session: AsyncSession,
):
    """Test that SLA check ignores resolved and rejected reports."""
    files, data = make_report_form(citizen_user, "مشكلة إنارة تم حلها بالكامل في حي غرب", "lighting")
    resp = await client.post("/api/v1/reports", data=data, files=files, headers=citizen_headers)
    report_id = resp.json()["id"]

    # Transition to resolved
    await client.patch(f"/api/v1/reports/{report_id}/status", json={"new_status": "routed"}, headers=officer_headers)
    await client.patch(f"/api/v1/reports/{report_id}/status", json={"new_status": "in_progress"}, headers=officer_headers)
    await client.patch(f"/api/v1/reports/{report_id}/status", json={"new_status": "resolved", "note": "Resolved"}, headers=officer_headers)

    # Rewind 200 hours into past
    await client.post("/api/v1/test/time-travel", json={"report_id": report_id, "hours_ago": 200.0})

    # Trigger SLA check
    check_resp = await client.post("/api/v1/admin/run-sla-check", headers=officer_headers)
    assert check_resp.status_code == 200

    # Ensure report remains resolved, not escalated
    rep_res = await db_session.execute(select(Report).where(Report.id == uuid.UUID(report_id)))
    report = rep_res.scalar_one()
    assert report.status == ReportStatusEnum.RESOLVED.value
    assert report.escalation_level == 0
