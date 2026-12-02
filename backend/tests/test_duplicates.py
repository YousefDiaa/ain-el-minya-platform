"""Unit and Integration tests for duplicate detection service and lifecycle."""
from datetime import datetime, timedelta, timezone
import json
import uuid
import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.reports import Report, ReportStatusEnum
from app.models.users import User
from app.services.geo_service import offset_coordinate_meters
from app.services.watermark_service import compute_watermark_signature


def make_report_form(user: User, description: str, category: str, lat: float, lng: float):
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
async def test_duplicate_within_100m_and_72h_detected(
    client: AsyncClient,
    citizen_user: User,
    citizen_headers: dict,
    officer_user: User,
    make_auth_headers,
):
    """Test that a second report within 100m, same category, and 72h is marked duplicate."""
    lat_orig = 28.109885
    lng_orig = 30.750301

    # First report
    files1, data1 = make_report_form(citizen_user, "البلاغ الأصلي: كسر خط مياه رئيسي بالشارع", "water", lat_orig, lng_orig)
    resp1 = await client.post("/api/v1/reports", data=data1, files=files1, headers=citizen_headers)
    assert resp1.status_code == 201
    rep1_id = resp1.json()["id"]
    rep1_num = resp1.json()["report_number"]
    assert resp1.json()["status"] in ("submitted", "routed")

    # Second report ~50 meters away (offset bearing 90 degrees)
    lat_close, lng_close = offset_coordinate_meters(lat_orig, lng_orig, distance_meters=50.0)
    files2, data2 = make_report_form(officer_user, "بلاغ مطابق من مواطن آخر في نفس الموقع للكسر", "water", lat_close, lng_close)
    resp2 = await client.post("/api/v1/reports", data=data2, files=files2, headers=make_auth_headers(officer_user))
    assert resp2.status_code == 201
    rep2_body = resp2.json()
    assert rep2_body["status"] == "duplicate"
    assert rep2_body["duplicate_of"] == rep1_id


@pytest.mark.asyncio
async def test_non_duplicate_beyond_100m(
    client: AsyncClient,
    citizen_user: User,
    citizen_headers: dict,
):
    """Test that a report >100m away (e.g. 300m) is NOT marked duplicate."""
    lat_orig = 28.109885
    lng_orig = 30.750301

    files1, data1 = make_report_form(citizen_user, "البلاغ الأول في الموقع الأصلي تماماً", "water", lat_orig, lng_orig)
    resp1 = await client.post("/api/v1/reports", data=data1, files=files1, headers=citizen_headers)
    assert resp1.status_code == 201
    assert resp1.json()["status"] != "duplicate"

    # Second report 300 meters away
    lat_far, lng_far = offset_coordinate_meters(lat_orig, lng_orig, distance_meters=300.0)
    files2, data2 = make_report_form(citizen_user, "البلاغ الثاني في موقع يبعد 300 متر عن الأول", "water", lat_far, lng_far)
    resp2 = await client.post("/api/v1/reports", data=data2, files=files2, headers=citizen_headers)
    assert resp2.status_code == 201
    assert resp2.json()["status"] != "duplicate"
    assert resp2.json()["duplicate_of"] is None


@pytest.mark.asyncio
async def test_different_category_same_location_not_duplicate(
    client: AsyncClient,
    citizen_user: User,
    citizen_headers: dict,
):
    """Test that different category at the same location is NOT marked duplicate."""
    lat = 28.109885
    lng = 30.750301

    # Report 1: water
    files1, data1 = make_report_form(citizen_user, "بلاغ تسريب مياه عمومي في الشارع الرئيسي", "water", lat, lng)
    resp1 = await client.post("/api/v1/reports", data=data1, files=files1, headers=citizen_headers)
    assert resp1.status_code == 201

    # Report 2: road damage at exact same location
    files2, data2 = make_report_form(citizen_user, "بلاغ هبوط أرضي وحفرة عميقة في الأسفلت", "road", lat, lng)
    resp2 = await client.post("/api/v1/reports", data=data2, files=files2, headers=citizen_headers)
    assert resp2.status_code == 201
    assert resp2.json()["status"] != "duplicate"
    assert resp2.json()["duplicate_of"] is None


@pytest.mark.asyncio
async def test_duplicate_not_matched_if_original_resolved(
    client: AsyncClient,
    citizen_user: User,
    citizen_headers: dict,
    officer_headers: dict,
    db_session: AsyncSession,
):
    """Test that an existing resolved report does NOT trigger duplicate detection for a new issue."""
    lat = 28.109885
    lng = 30.750301

    # Report 1
    files1, data1 = make_report_form(citizen_user, "بلاغ مشكلة إنارة في العمود الرئيسي بالشارع", "lighting", lat, lng)
    resp1 = await client.post("/api/v1/reports", data=data1, files=files1, headers=citizen_headers)
    rep1_id = resp1.json()["id"]

    # Transition report 1 to routed -> in_progress -> resolved
    await client.patch(f"/api/v1/reports/{rep1_id}/status", json={"new_status": "routed"}, headers=officer_headers)
    await client.patch(f"/api/v1/reports/{rep1_id}/status", json={"new_status": "in_progress"}, headers=officer_headers)
    await client.patch(f"/api/v1/reports/{rep1_id}/status", json={"new_status": "resolved", "note": "Fixed"}, headers=officer_headers)

    # Report 2 at same location
    files2, data2 = make_report_form(citizen_user, "بلاغ جديد عن عطل في نفس العمود بعد الإصلاح", "lighting", lat, lng)
    resp2 = await client.post("/api/v1/reports", data=data2, files=files2, headers=citizen_headers)
    assert resp2.status_code == 201
    assert resp2.json()["status"] != "duplicate"
    assert resp2.json()["duplicate_of"] is None
