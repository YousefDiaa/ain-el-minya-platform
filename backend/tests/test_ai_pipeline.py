"""Unit and Integration tests for AI vision pipeline and priority assignment."""
from datetime import datetime, timezone
import json
import uuid
import pytest
from httpx import AsyncClient

from app.models.users import User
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


@pytest.mark.asyncio
async def test_ai_assigns_confidence_and_verification_flags(
    client: AsyncClient,
    citizen_user: User,
    citizen_headers: dict,
):
    """Test standard report submission receives high confidence and ai_verified=True."""
    files, data = make_report_form(citizen_user, "رصد عطل في كشافات الإنارة بشارع كورنيش النيل بالمنيا", "lighting")
    resp = await client.post("/api/v1/reports", data=data, files=files, headers=citizen_headers)
    assert resp.status_code == 201
    body = resp.json()
    assert body["ai_verified"] is True
    assert body["ai_confidence"] >= 0.80
    assert body["needs_human_review"] is False


@pytest.mark.asyncio
async def test_critical_flood_emergency_priority_assignment(
    client: AsyncClient,
    citizen_user: User,
    citizen_headers: dict,
):
    """Test emergency flood/collapse keywords set priority=critical and 12h SLA."""
    desc = "غرق الشارع الرئيسي بسبب انفجار ماسورة ضخمة وتهديد المنازل بالانهيار"
    files, data = make_report_form(citizen_user, desc, "water")
    resp = await client.post("/api/v1/reports", data=data, files=files, headers=citizen_headers)
    assert resp.status_code == 201
    body = resp.json()
    assert body["ai_priority"] == "critical"

    # Verify ~12 hour SLA duration
    created_at = datetime.fromisoformat(body["created_at"])
    sla_deadline = datetime.fromisoformat(body["sla_deadline"])
    diff_hours = (sla_deadline - created_at).total_seconds() / 3600.0
    assert 11.5 <= diff_hours <= 12.5


@pytest.mark.asyncio
async def test_road_damage_default_priority_assignment(
    client: AsyncClient,
    citizen_user: User,
    citizen_headers: dict,
):
    """Test road category defaults to medium priority and 72h SLA."""
    desc = "وجود حفرة عميقة وهبوط في طبقة الأسفلت بالطريق الدائري بالمنيا"
    files, data = make_report_form(citizen_user, desc, "road")
    resp = await client.post("/api/v1/reports", data=data, files=files, headers=citizen_headers)
    assert resp.status_code == 201
    body = resp.json()
    assert body["ai_priority"] == "medium"

    created_at = datetime.fromisoformat(body["created_at"])
    sla_deadline = datetime.fromisoformat(body["sla_deadline"])
    diff_hours = (sla_deadline - created_at).total_seconds() / 3600.0
    assert 71.5 <= diff_hours <= 72.5


@pytest.mark.asyncio
async def test_garbage_default_priority_assignment(
    client: AsyncClient,
    citizen_user: User,
    citizen_headers: dict,
):
    """Test garbage category defaults to low priority and 168h (7 days) SLA."""
    desc = "تراكم أكوام القمامة والمخلفات الصلبة أمام المدارس في حي المنيا الجديدة"
    files, data = make_report_form(citizen_user, desc, "garbage")
    resp = await client.post("/api/v1/reports", data=data, files=files, headers=citizen_headers)
    assert resp.status_code == 201
    body = resp.json()
    assert body["ai_priority"] == "low"

    created_at = datetime.fromisoformat(body["created_at"])
    sla_deadline = datetime.fromisoformat(body["sla_deadline"])
    diff_hours = (sla_deadline - created_at).total_seconds() / 3600.0
    assert 167.5 <= diff_hours <= 168.5


@pytest.mark.asyncio
async def test_suspicious_or_inappropriate_content_flags_human_review(
    client: AsyncClient,
    citizen_user: User,
    citizen_headers: dict,
):
    """Test objectionable keywords flag report for human review and routes to pending_review."""
    desc = "محتوى غير لائق inappropriate ومرفوض للمراجعة البشرية فورا"
    files, data = make_report_form(citizen_user, desc, "other")
    resp = await client.post("/api/v1/reports", data=data, files=files, headers=citizen_headers)
    assert resp.status_code == 201
    body = resp.json()
    assert body["needs_human_review"] is True
    assert body["status"] == "pending_review"
    assert body["ai_confidence"] < 0.75


@pytest.mark.asyncio
async def test_ai_generates_bilingual_descriptions(
    client: AsyncClient,
    citizen_user: User,
    citizen_headers: dict,
):
    """Test AI analysis populates Arabic and English descriptive summaries."""
    files, data = make_report_form(citizen_user, "رصد تسريب مياه من ماسورة عمومية بالحي الغربي", "water")
    resp = await client.post("/api/v1/reports", data=data, files=files, headers=citizen_headers)
    assert resp.status_code == 201
    body = resp.json()
    assert body["ai_description_ar"] is not None and len(body["ai_description_ar"]) > 5
    assert body["ai_description_en"] is not None and len(body["ai_description_en"]) > 5
    assert isinstance(body["ai_tags"], list)
    assert len(body["ai_tags"]) > 0
