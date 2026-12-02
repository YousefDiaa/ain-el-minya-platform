"""Unit and Integration tests for notifications API and lifecycle."""
from datetime import datetime, timezone
import json
import uuid
import pytest
from httpx import AsyncClient

from app.models.users import User
from app.services.watermark_service import compute_watermark_signature


def make_report_form(user: User, description: str = "رصد مشكلة مياه في الشارع الرئيسي بالمنيا"):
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
        "category": "water",
        "lat": lat,
        "lng": lng,
        "address": "شارع الجمهورية، المنيا",
        "district": "el_minya_city",
        "photo_metadata": json.dumps(metadata),
        "photo_signature": signature,
    }
    return files, data


@pytest.mark.asyncio
async def test_citizen_receives_confirmation_notification(
    client: AsyncClient,
    citizen_user: User,
    citizen_headers: dict,
):
    """Test that submitting a report generates a confirmation notification for the citizen."""
    files, data = make_report_form(citizen_user)
    resp = await client.post("/api/v1/reports", data=data, files=files, headers=citizen_headers)
    assert resp.status_code == 201
    report_num = resp.json()["report_number"]

    # Fetch citizen notifications
    notif_resp = await client.get("/api/v1/notifications", headers=citizen_headers)
    assert notif_resp.status_code == 200
    notifications = notif_resp.json()
    assert len(notifications) >= 1
    confirm_notif = notifications[0]
    assert confirm_notif["type"] == "confirmation"
    assert confirm_notif["is_read"] is False
    assert report_num in confirm_notif["title_ar"] or report_num in confirm_notif["title_en"]


@pytest.mark.asyncio
async def test_citizen_receives_resolution_notification(
    client: AsyncClient,
    citizen_user: User,
    citizen_headers: dict,
    officer_headers: dict,
):
    """Test that resolving a report generates a resolution notification for the citizen."""
    files, data = make_report_form(citizen_user)
    resp = await client.post("/api/v1/reports", data=data, files=files, headers=citizen_headers)
    report_id = resp.json()["id"]

    # Transition to routed -> in_progress -> resolved
    await client.patch(f"/api/v1/reports/{report_id}/status", json={"new_status": "routed"}, headers=officer_headers)
    await client.patch(f"/api/v1/reports/{report_id}/status", json={"new_status": "in_progress"}, headers=officer_headers)
    await client.patch(f"/api/v1/reports/{report_id}/status", json={"new_status": "resolved", "note": "تم الإصلاح بنجاح"}, headers=officer_headers)

    notif_resp = await client.get("/api/v1/notifications", headers=citizen_headers)
    assert notif_resp.status_code == 200
    types = [n["type"] for n in notif_resp.json()]
    assert "resolution" in types


@pytest.mark.asyncio
async def test_mark_notification_as_read(
    client: AsyncClient,
    citizen_user: User,
    citizen_headers: dict,
):
    """Test marking a notification as read."""
    files, data = make_report_form(citizen_user)
    await client.post("/api/v1/reports", data=data, files=files, headers=citizen_headers)

    notifs = (await client.get("/api/v1/notifications", headers=citizen_headers)).json()
    notif_id = notifs[0]["id"]
    assert notifs[0]["is_read"] is False

    read_resp = await client.patch(f"/api/v1/notifications/{notif_id}/read", headers=citizen_headers)
    assert read_resp.status_code == 200
    assert read_resp.json()["id"] == notif_id

    # Verify updated
    updated_notifs = (await client.get("/api/v1/notifications", headers=citizen_headers)).json()
    matched = next(n for n in updated_notifs if n["id"] == notif_id)
    assert matched["is_read"] is True


@pytest.mark.asyncio
async def test_mark_notification_errors(
    client: AsyncClient,
    citizen_user: User,
    citizen_headers: dict,
    officer_headers: dict,
):
    """Test 404 for non-existent and 403 for other user's notification."""
    fake_id = str(uuid.uuid4())
    not_found = await client.patch(f"/api/v1/notifications/{fake_id}/read", headers=citizen_headers)
    assert not_found.status_code == 404

    # Citizen creates notification
    files, data = make_report_form(citizen_user)
    await client.post("/api/v1/reports", data=data, files=files, headers=citizen_headers)
    notifs = (await client.get("/api/v1/notifications", headers=citizen_headers)).json()
    cit_notif_id = notifs[0]["id"]

    # Officer attempts to mark citizen's notification as read -> 403
    forbidden = await client.patch(f"/api/v1/notifications/{cit_notif_id}/read", headers=officer_headers)
    assert forbidden.status_code == 403
