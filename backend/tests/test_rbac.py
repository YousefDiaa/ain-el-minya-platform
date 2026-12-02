"""Role-Based Access Control (RBAC) tests across all 6 roles."""
import pytest
from httpx import AsyncClient
from app.models.users import User


@pytest.mark.asyncio
async def test_rbac_user_listing_unauthorized_roles(
    client: AsyncClient,
    citizen_headers: dict,
    field_tech_headers: dict,
    officer_headers: dict,
    moderator_headers: dict,
):
    """Verify that citizen, field_tech, officer, and moderator cannot access admin user list."""
    for headers in [citizen_headers, field_tech_headers, officer_headers, moderator_headers]:
        resp = await client.get("/api/v1/users", headers=headers)
        assert resp.status_code == 403
        detail = resp.json()["detail"]
        assert detail["code"] == "INSUFFICIENT_PERMISSIONS"


@pytest.mark.asyncio
async def test_rbac_user_listing_authorized_roles(
    client: AsyncClient,
    supervisor_headers: dict,
    admin_headers: dict,
):
    """Verify that supervisor and super_admin can access the user listing."""
    resp_sup = await client.get("/api/v1/users", headers=supervisor_headers)
    assert resp_sup.status_code == 200
    assert isinstance(resp_sup.json(), list)

    resp_admin = await client.get("/api/v1/users", headers=admin_headers)
    assert resp_admin.status_code == 200
    assert isinstance(resp_admin.json(), list)


@pytest.mark.asyncio
async def test_rbac_admin_update_user_permissions(
    client: AsyncClient,
    supervisor_headers: dict,
    admin_headers: dict,
    citizen_user: User,
):
    """Verify that only super_admin can update user ban/role status, supervisor is forbidden."""
    url = f"/api/v1/users/{citizen_user.id}"

    # Supervisor attempt -> 403
    sup_resp = await client.patch(
        url,
        headers=supervisor_headers,
        json={"is_banned": True, "ban_reason": "Supervisor attempted ban"},
    )
    assert sup_resp.status_code == 403
    assert sup_resp.json()["detail"]["code"] == "INSUFFICIENT_PERMISSIONS"

    # Super Admin attempt -> 200
    admin_resp = await client.patch(
        url,
        headers=admin_headers,
        json={"is_banned": True, "ban_reason": "Admin ban confirmed"},
    )
    assert admin_resp.status_code == 200
    assert admin_resp.json()["is_banned"] is True
    assert admin_resp.json()["ban_reason"] == "Admin ban confirmed"
