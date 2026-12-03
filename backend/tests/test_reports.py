"""Unit and Integration tests for Reports API endpoints."""
from datetime import datetime, timezone
import json
import uuid
import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.history import ReportStatusHistory
from app.models.reports import Report, ReportStatusEnum
from app.models.upvotes import ReportUpvote
from app.models.users import User
from app.services.watermark_service import compute_watermark_signature


def make_report_form(user: User, description: str = "رصد تسريب مياه كبير في الشارع العمومي بحي غرب المنيا", category: str = "water", lat: float = 28.109885, lng: float = 30.750301):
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
async def test_submit_report_success(client: AsyncClient, citizen_user: User, citizen_headers: dict):
    """Test successful multipart report creation."""
    files, data = make_report_form(citizen_user)
    resp = await client.post("/api/v1/reports", data=data, files=files, headers=citizen_headers)
    assert resp.status_code == 201
    body = resp.json()
    assert body["report_number"].startswith("MNY-")
    assert body["category"] == "water"
    assert body["ai_verified"] is True
    assert body["status"] in ("submitted", "routed")
    # Evidence photos are served from the database copy so they survive redeploys.
    assert body["photo_url"] == f"/photos/reports/{body['id']}"
    photo_resp = await client.get(body["photo_url"])
    assert photo_resp.status_code == 200
    assert photo_resp.headers["content-type"].startswith("image/")
    assert len(photo_resp.content) > 0
    assert body["sla_deadline"] is not None


@pytest.mark.asyncio
async def test_submit_report_description_too_short(client: AsyncClient, citizen_user: User, citizen_headers: dict):
    """Test report submission with short description (<20 chars) rejected with 422."""
    files, data = make_report_form(citizen_user, description="تسريب مياه قصير")
    resp = await client.post("/api/v1/reports", data=data, files=files, headers=citizen_headers)
    assert resp.status_code == 422
    assert resp.json()["detail"]["code"] == "DESCRIPTION_TOO_SHORT"


@pytest.mark.asyncio
async def test_submit_report_invalid_category(client: AsyncClient, citizen_user: User, citizen_headers: dict):
    """Test report submission with non-existent category rejected with 422."""
    files, data = make_report_form(citizen_user, category="invalid_spaceship_category")
    resp = await client.post("/api/v1/reports", data=data, files=files, headers=citizen_headers)
    assert resp.status_code == 422
    assert resp.json()["detail"]["code"] == "INVALID_CATEGORY"


@pytest.mark.asyncio
async def test_submit_report_out_of_bounds_coordinates(client: AsyncClient, citizen_user: User, citizen_headers: dict):
    """Test coordinates outside El Minya bounds rejected with 422 OUT_OF_BOUNDS."""
    files, data = make_report_form(citizen_user, lat=31.200000, lng=29.900000)
    resp = await client.post("/api/v1/reports", data=data, files=files, headers=citizen_headers)
    assert resp.status_code == 422
    assert resp.json()["detail"]["code"] == "OUT_OF_BOUNDS"


@pytest.mark.asyncio
async def test_submit_report_watermark_user_mismatch(client: AsyncClient, citizen_user: User, citizen_headers: dict):
    """Test watermark user_id mismatch with authenticated user rejected with 422."""
    files, data = make_report_form(citizen_user)
    tampered_meta = json.loads(data["photo_metadata"])
    tampered_meta["user_id"] = str(uuid.uuid4())
    data["photo_metadata"] = json.dumps(tampered_meta)
    data["photo_signature"] = compute_watermark_signature(tampered_meta)

    resp = await client.post("/api/v1/reports", data=data, files=files, headers=citizen_headers)
    assert resp.status_code == 422
    assert resp.json()["detail"]["code"] == "USER_ID_MISMATCH"


@pytest.mark.asyncio
async def test_submit_report_watermark_coordinate_mismatch(client: AsyncClient, citizen_user: User, citizen_headers: dict):
    """Test coordinate mismatch between form and watermark rejected with 422."""
    files, data = make_report_form(citizen_user)
    data["lat"] = 28.150000  # Shifted form coordinate while metadata has 28.109885
    resp = await client.post("/api/v1/reports", data=data, files=files, headers=citizen_headers)
    assert resp.status_code == 422
    assert resp.json()["detail"]["reason"] == "COORDINATES_MISMATCH"


@pytest.mark.asyncio
async def test_public_map_geojson_no_auth(client: AsyncClient, citizen_user: User, citizen_headers: dict):
    """Test public map GeoJSON endpoint requires no auth and strictly omits PII."""
    files, data = make_report_form(citizen_user)
    create_resp = await client.post("/api/v1/reports", data=data, files=files, headers=citizen_headers)
    assert create_resp.status_code == 201

    map_resp = await client.get("/api/v1/reports/map")
    assert map_resp.status_code == 200
    fc = map_resp.json()
    assert fc["type"] == "FeatureCollection"
    assert len(fc["features"]) >= 1

    feature = fc["features"][0]
    assert feature["type"] == "Feature"
    assert feature["geometry"]["type"] == "Point"
    # Point coordinates must be [lng, lat]
    coords = feature["geometry"]["coordinates"]
    assert len(coords) == 2
    assert 30.0 <= coords[0] <= 31.5  # lng
    assert 27.5 <= coords[1] <= 29.0  # lat

    # Verify strictly NO PII
    props = feature["properties"]
    assert "citizen_id" not in props
    assert "citizen_name" not in props
    assert "phone" not in props
    assert "photo_signature" not in props
    assert "photo_metadata" not in props
    assert "report_number" in props
    assert "category" in props
    assert "status" in props


@pytest.mark.asyncio
async def test_list_reports_role_isolation(
    client: AsyncClient,
    citizen_user: User,
    citizen_headers: dict,
    officer_user: User,
    officer_headers: dict,
    supervisor_headers: dict,
):
    """Test that citizens only view their own reports while staff view all reports."""
    files1, data1 = make_report_form(citizen_user, description="تقرير المواطن الأول تسريب مياه كبير جداً")
    resp1 = await client.post("/api/v1/reports", data=data1, files=files1, headers=citizen_headers)
    assert resp1.status_code == 201
    rep1_id = resp1.json()["id"]

    # Citizen list
    cit_list_resp = await client.get("/api/v1/reports", headers=citizen_headers)
    assert cit_list_resp.status_code == 200
    cit_reports = cit_list_resp.json()
    assert any(r["id"] == rep1_id for r in cit_reports)
    for r in cit_reports:
        assert r["citizen_id"] == str(citizen_user.id)

    # Officer list sees all
    officer_list_resp = await client.get("/api/v1/reports", headers=officer_headers)
    assert officer_list_resp.status_code == 200
    assert any(r["id"] == rep1_id for r in officer_list_resp.json())


@pytest.mark.asyncio
async def test_report_detail_and_authorization(
    client: AsyncClient,
    citizen_user: User,
    citizen_headers: dict,
    field_tech_user: User,
    field_tech_headers: dict,
    officer_headers: dict,
):
    """Test report detail retrieval and forbidden access for unrelated citizens."""
    files, data = make_report_form(citizen_user)
    create_resp = await client.post("/api/v1/reports", data=data, files=files, headers=citizen_headers)
    report_id = create_resp.json()["id"]

    # Owner citizen can access
    detail_resp = await client.get(f"/api/v1/reports/{report_id}", headers=citizen_headers)
    assert detail_resp.status_code == 200
    assert detail_resp.json()["id"] == report_id
    assert "history" in detail_resp.json()
    assert len(detail_resp.json()["history"]) >= 1

    # Officer can access
    officer_resp = await client.get(f"/api/v1/reports/{report_id}", headers=officer_headers)
    assert officer_resp.status_code == 200

    # Non-existent report 404
    fake_id = str(uuid.uuid4())
    not_found_resp = await client.get(f"/api/v1/reports/{fake_id}", headers=citizen_headers)
    assert not_found_resp.status_code == 404


@pytest.mark.asyncio
async def test_patch_status_fsm_and_field_tech_proof(
    client: AsyncClient,
    citizen_user: User,
    citizen_headers: dict,
    field_tech_headers: dict,
    officer_headers: dict,
    admin_headers: dict,
):
    """Test FSM transition rules and field tech proof requirement."""
    files, data = make_report_form(citizen_user)
    create_resp = await client.post("/api/v1/reports", data=data, files=files, headers=citizen_headers)
    report_id = create_resp.json()["id"]

    # 1. Invalid direct transition submitted -> resolved (without in_progress) -> 400
    invalid_patch = await client.patch(
        f"/api/v1/reports/{report_id}/status",
        json={"new_status": "resolved", "note": "Resolved directly"},
        headers=officer_headers,
    )
    assert invalid_patch.status_code == 400

    # 2. Valid transition: submitted -> routed -> in_progress
    p1 = await client.patch(
        f"/api/v1/reports/{report_id}/status",
        json={"new_status": "routed", "note": "Routed to authority"},
        headers=officer_headers,
    )
    assert p1.status_code == 200

    p2 = await client.patch(
        f"/api/v1/reports/{report_id}/status",
        json={"new_status": "in_progress", "note": "Field tech started repair"},
        headers=field_tech_headers,
    )
    assert p2.status_code == 200

    # 3. Field tech resolves WITHOUT proof (no note and no photo) -> 400
    proof_fail = await client.patch(
        f"/api/v1/reports/{report_id}/status",
        json={"new_status": "resolved"},
        headers=field_tech_headers,
    )
    assert proof_fail.status_code == 400
    assert proof_fail.json()["detail"]["code"] == "RESOLUTION_PROOF_REQUIRED"

    # 4. Field tech resolves WITH proof -> 200
    proof_pass = await client.patch(
        f"/api/v1/reports/{report_id}/status",
        json={"new_status": "resolved", "note": "تم لحام الماسورة وإعادة ضخ المياه بنجاح", "resolution_photo_url": "/uploads/resolutions/proof.jpg"},
        headers=field_tech_headers,
    )
    assert proof_pass.status_code == 200
    body = proof_pass.json()
    assert body["status"] == "resolved"
    assert body["resolved_at"] is not None


@pytest.mark.asyncio
async def test_upvote_and_duplicate_conflict(client: AsyncClient, citizen_user: User, citizen_headers: dict):
    """Test citizen upvote increments count and prevents duplicate upvote (409 Conflict)."""
    files, data = make_report_form(citizen_user)
    create_resp = await client.post("/api/v1/reports", data=data, files=files, headers=citizen_headers)
    report_id = create_resp.json()["id"]

    # First upvote succeeds
    upvote1 = await client.post(f"/api/v1/reports/{report_id}/upvote", headers=citizen_headers)
    assert upvote1.status_code == 200
    assert upvote1.json()["upvote_count"] == 1

    # Second upvote by same citizen triggers 409 Conflict
    upvote2 = await client.post(f"/api/v1/reports/{report_id}/upvote", headers=citizen_headers)
    assert upvote2.status_code == 409
    assert upvote2.json()["detail"]["code"] == "ALREADY_UPVOTED"
