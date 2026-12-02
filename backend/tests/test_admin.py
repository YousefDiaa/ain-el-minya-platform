"""Unit and Integration tests for Admin Dashboard, KPIs, and Analytics endpoints."""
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
async def test_admin_dashboard_kpis(
    client: AsyncClient,
    citizen_user: User,
    citizen_headers: dict,
    officer_headers: dict,
):
    """Test dashboard overview KPIs accurately reflect report totals and closures."""
    # Create two reports
    f1, d1 = make_report_form(citizen_user, "البلاغ الأول لمتابعة لوحة المؤشرات للمسؤولين", "water")
    r1 = await client.post("/api/v1/reports", data=d1, files=f1, headers=citizen_headers)
    rep1_id = r1.json()["id"]

    f2, d2 = make_report_form(citizen_user, "البلاغ الثاني لمتابعة لوحة المؤشرات للمسؤولين", "road")
    await client.post("/api/v1/reports", data=d2, files=f2, headers=citizen_headers)

    # Resolve report 1
    await client.patch(f"/api/v1/reports/{rep1_id}/status", json={"new_status": "routed"}, headers=officer_headers)
    await client.patch(f"/api/v1/reports/{rep1_id}/status", json={"new_status": "in_progress"}, headers=officer_headers)
    await client.patch(f"/api/v1/reports/{rep1_id}/status", json={"new_status": "resolved", "note": "Resolved"}, headers=officer_headers)

    # Query admin dashboard
    dash_resp = await client.get("/api/v1/admin/dashboard", headers=officer_headers)
    assert dash_resp.status_code == 200
    dash = dash_resp.json()
    assert dash["total_reports"] >= 2
    assert dash["resolved_count"] >= 1
    assert dash["resolved_percentage"] > 0.0
    assert dash["pending_count"] >= 1


@pytest.mark.asyncio
async def test_admin_analytics_kpis(
    client: AsyncClient,
    citizen_user: User,
    citizen_headers: dict,
    officer_headers: dict,
):
    """Test detailed KPI analytics breakdown by category and citizen involvement."""
    f, d = make_report_form(citizen_user, "رصد مشكلة قمامة وتراكم مخلفات بالشارع العام", "garbage")
    await client.post("/api/v1/reports", data=d, files=f, headers=citizen_headers)

    # Test both /kpis and /analytics/kpis aliases
    kpi_resp = await client.get("/api/v1/admin/analytics/kpis", headers=officer_headers)
    assert kpi_resp.status_code == 200
    kpi = kpi_resp.json()
    assert "garbage" in kpi["category_breakdown"]
    assert kpi["registered_citizens"] >= 1
    assert "sla_compliance_rate" in kpi

    alias_resp = await client.get("/api/v1/admin/kpis", headers=officer_headers)
    assert alias_resp.status_code == 200


@pytest.mark.asyncio
async def test_admin_heatmap_points(
    client: AsyncClient,
    citizen_user: User,
    citizen_headers: dict,
    officer_headers: dict,
):
    """Test heatmap coordinates and priority weighting."""
    f, d = make_report_form(citizen_user, "رصد هبوط أرضي وتكسير في الأسفلت بالطريق", "road")
    r = await client.post("/api/v1/reports", data=d, files=f, headers=citizen_headers)
    rep_id = r.json()["id"]

    # Add an upvote to increase weight
    await client.post(f"/api/v1/reports/{rep_id}/upvote", headers=citizen_headers)

    heat_resp = await client.get("/api/v1/admin/analytics/heatmap", headers=officer_headers)
    assert heat_resp.status_code == 200
    points = heat_resp.json()["points"]
    assert len(points) >= 1
    p = points[0]
    assert 27.5 <= p["lat"] <= 29.0
    assert 30.0 <= p["lng"] <= 31.5
    assert p["weight"] >= 2.0  # priority medium (2) + upvote (1) = 3.0


@pytest.mark.asyncio
async def test_admin_analytics_snapshots_aggregation(
    client: AsyncClient,
    citizen_user: User,
    citizen_headers: dict,
    supervisor_headers: dict,
    officer_headers: dict,
):
    """Test snapshot aggregation trigger and historical list retrieval."""
    f, d = make_report_form(citizen_user, "تقرير رصد للأرشفة والتحليل الإحصائي اليومي", "water")
    await client.post("/api/v1/reports", data=d, files=f, headers=citizen_headers)

    run_snap_resp = await client.post("/api/v1/admin/run-analytics-snapshot", headers=supervisor_headers)
    assert run_snap_resp.status_code == 200
    assert run_snap_resp.json()["snapshots_created"] >= 1

    list_snap_resp = await client.get("/api/v1/admin/analytics/snapshots", headers=officer_headers)
    assert list_snap_resp.status_code == 200
    assert len(list_snap_resp.json()) >= 1


@pytest.mark.asyncio
async def test_admin_endpoints_rbac_restriction(
    client: AsyncClient,
    citizen_headers: dict,
):
    """Test citizens are rejected with 403 Forbidden from admin endpoints."""
    d_resp = await client.get("/api/v1/admin/dashboard", headers=citizen_headers)
    assert d_resp.status_code == 403

    k_resp = await client.get("/api/v1/admin/kpis", headers=citizen_headers)
    assert k_resp.status_code == 403

    h_resp = await client.get("/api/v1/admin/heatmap", headers=citizen_headers)
    assert h_resp.status_code == 403

    s_resp = await client.post("/api/v1/admin/run-sla-check", headers=citizen_headers)
    assert s_resp.status_code == 403
