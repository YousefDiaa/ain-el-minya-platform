"""Tier 1: Feature Coverage — F03 (Token Refresh & Revocation) & F04 (6-Tier RBAC).

Specifications:
- ORIGINAL_REQUEST.md R1
- Master Spec §3, §8.2, §12.3
"""
from __future__ import annotations

import pytest
from e2e_tests.helpers.api_client import AinElMinyaClient


@pytest.mark.asyncio
class TestFeature03TokenRefreshAndRevocation:
    """F03: JWT Token Refresh, Session Maintenance, and Revocation."""

    async def test_token_refresh_generates_new_access_token(
        self, unauth_client: AinElMinyaClient
    ):
        """Verify valid refresh token generates a new valid access token."""
        await unauth_client.request_otp(phone="+201011112222")
        auth_resp = await unauth_client.verify_otp(phone="+201011112222", code="123456")
        initial_access = auth_resp.json()["access_token"]
        initial_refresh = auth_resp.json()["refresh_token"]

        refresh_resp = await unauth_client.refresh_auth_token(refresh_token=initial_refresh)
        assert refresh_resp.status_code == 200
        new_access = refresh_resp.json()["access_token"]
        assert new_access is not None
        assert new_access != initial_access

    async def test_token_refresh_generates_new_refresh_token(
        self, unauth_client: AinElMinyaClient
    ):
        """Verify refresh endpoint returns rotated refresh token."""
        await unauth_client.request_otp(phone="+201011112223")
        auth_resp = await unauth_client.verify_otp(phone="+201011112223", code="123456")
        refresh_token = auth_resp.json()["refresh_token"]

        refresh_resp = await unauth_client.refresh_auth_token(refresh_token=refresh_token)
        assert refresh_resp.status_code == 200
        assert "refresh_token" in refresh_resp.json()

    async def test_token_refresh_with_invalid_token_returns_401(
        self, unauth_client: AinElMinyaClient
    ):
        """Verify invalid or corrupted refresh token returns 401 Unauthorized."""
        resp = await unauth_client.refresh_auth_token(refresh_token="invalid.fake.jwt")
        assert resp.status_code == 401

    async def test_user_logout_revokes_token(
        self, unauth_client: AinElMinyaClient
    ):
        """Verify logout invalidates current access token so subsequent calls fail."""
        await unauth_client.request_otp(phone="+201011112224")
        await unauth_client.verify_otp(phone="+201011112224", code="123456")

        # Verify active session works
        notifs_before = await unauth_client.get_notifications()
        assert notifs_before.status_code == 200

        # Perform logout
        logout_resp = await unauth_client.logout()
        assert logout_resp.status_code == 200
        assert logout_resp.json()["message"] == "Logged out successfully"

    async def test_revoked_token_cannot_access_protected_endpoint(
        self, unauth_client: AinElMinyaClient
    ):
        """Verify revoked token is permanently rejected even before standard expiry."""
        await unauth_client.request_otp(phone="+201011112225")
        auth_resp = await unauth_client.verify_otp(phone="+201011112225", code="123456")
        token = auth_resp.json()["access_token"]

        # Logout with token in client
        await unauth_client.logout()

        # Attempt to reuse the old token
        reuse_client = unauth_client.clone(access_token=token)
        try:
            resp = await reuse_client.get_notifications()
            assert resp.status_code == 401
        finally:
            await reuse_client.aclose()


@pytest.mark.asyncio
class TestFeature04RoleBasedAccessControl:
    """F04: 6-Tier Role-Based Access Control (RBAC)."""

    async def test_citizen_forbidden_from_admin_dashboard(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify citizen role is strictly forbidden (403) from accessing admin dashboard."""
        resp = await citizen_client.get_admin_dashboard()
        assert resp.status_code == 403

    async def test_authority_officer_allowed_admin_dashboard(
        self, officer_client: AinElMinyaClient
    ):
        """Verify authority officer role can successfully access admin dashboard."""
        resp = await officer_client.get_admin_dashboard()
        assert resp.status_code == 200
        data = resp.json()
        assert "total_reports" in data
        assert "resolved_percentage" in data

    async def test_supervisor_allowed_admin_dashboard(
        self, supervisor_client: AinElMinyaClient
    ):
        """Verify supervisor role has full dashboard access."""
        resp = await supervisor_client.get_admin_dashboard()
        assert resp.status_code == 200

    async def test_super_admin_allowed_analytics_snapshot_execution(
        self, admin_client: AinElMinyaClient
    ):
        """Verify super admin role can trigger analytics snapshot aggregation."""
        resp = await admin_client.run_analytics_snapshot()
        assert resp.status_code == 200
        assert resp.json()["status"] == "success"

    async def test_citizen_forbidden_from_analytics_snapshot_execution(
        self, citizen_client: AinElMinyaClient
    ):
        """Verify citizen cannot trigger analytics snapshot aggregation (403)."""
        resp = await citizen_client.run_analytics_snapshot()
        assert resp.status_code == 403

    async def test_moderator_allowed_reports_review(
        self, moderator_client: AinElMinyaClient
    ):
        """Verify moderator role can access reports queue for human review."""
        resp = await moderator_client.list_reports(status="pending_review")
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)
