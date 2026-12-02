"""Opaque-Box Async HTTP REST API Client for Ain El Minya.

Provides a typed, resilient client wrapping all public and privileged endpoints
using httpx.AsyncClient with support for in-memory ASGI transport or live HTTP URLs.
"""
from __future__ import annotations

import json
from typing import Any, Dict, List, Optional, Tuple, Union

import httpx


class AinElMinyaClient:
    """Async client wrapping the Ain El Minya REST API."""

    def __init__(
        self,
        base_url: str = "http://test",
        app: Optional[Any] = None,
        access_token: Optional[str] = None,
        refresh_token: Optional[str] = None,
    ):
        self.base_url = base_url.rstrip("/")
        self.app = app
        self.access_token = access_token
        self.refresh_token = refresh_token

        if app is not None:
            # In-process ASGI transport
            self._client = httpx.AsyncClient(
                transport=httpx.ASGITransport(app=app),
                base_url=self.base_url,
                timeout=30.0,
            )
        else:
            # Live HTTP transport
            self._client = httpx.AsyncClient(
                base_url=self.base_url,
                timeout=30.0,
            )

    def clone(
        self,
        access_token: Optional[str] = None,
        refresh_token: Optional[str] = None,
    ) -> AinElMinyaClient:
        """Create a new client sharing transport/base_url configuration with optional token override.

        Safely handles both in-process ASGI and live HTTP transport modes.
        """
        app = getattr(self, "app", None)
        if app is None:
            transport = getattr(self._client, "_transport", None)
            app = getattr(transport, "app", None)
        return AinElMinyaClient(
            base_url=self.base_url,
            app=app,
            access_token=access_token if access_token is not None else self.access_token,
            refresh_token=refresh_token if refresh_token is not None else self.refresh_token,
        )

    async def aclose(self):
        """Close underlying httpx client session."""
        await self._client.aclose()

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.aclose()

    def _headers(self, custom_headers: Optional[Dict[str, str]] = None) -> Dict[str, str]:
        headers: Dict[str, str] = {}
        if self.access_token:
            headers["Authorization"] = f"Bearer {self.access_token}"
        if custom_headers:
            headers.update(custom_headers)
        return headers

    # ---------------------------------------------------------
    # Authentication Endpoints
    # ---------------------------------------------------------

    async def request_otp(
        self,
        phone: str,
        purpose: str = "login",
    ) -> httpx.Response:
        """Request 6-digit phone OTP."""
        return await self._client.post(
            "/api/v1/auth/request-otp",
            json={"phone": phone, "purpose": purpose},
        )

    async def verify_otp(
        self,
        phone: str,
        code: str = "123456",
        auto_set_tokens: bool = True,
    ) -> httpx.Response:
        """Verify phone OTP and optionally set bearer tokens."""
        resp = await self._client.post(
            "/api/v1/auth/verify-otp",
            json={"phone": phone, "code": code},
        )
        if resp.status_code == 200 and auto_set_tokens:
            data = resp.json()
            self.access_token = data.get("access_token")
            self.refresh_token = data.get("refresh_token")
        return resp

    async def refresh_auth_token(
        self,
        refresh_token: Optional[str] = None,
        auto_set_tokens: bool = True,
    ) -> httpx.Response:
        """Exchange refresh token for a new access token."""
        token_to_use = refresh_token or self.refresh_token
        resp = await self._client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": token_to_use or ""},
        )
        if resp.status_code == 200 and auto_set_tokens:
            data = resp.json()
            self.access_token = data.get("access_token")
            self.refresh_token = data.get("refresh_token")
        return resp

    async def logout(self) -> httpx.Response:
        """Logout and invalidate active token."""
        resp = await self._client.delete(
            "/api/v1/auth/logout",
            headers=self._headers(),
        )
        self.access_token = None
        self.refresh_token = None
        return resp

    # ---------------------------------------------------------
    # Catalogs
    # ---------------------------------------------------------

    async def get_categories(self) -> httpx.Response:
        """Fetch categories catalog."""
        return await self._client.get("/api/v1/categories")

    async def get_authorities(self) -> httpx.Response:
        """Fetch authorities catalog."""
        return await self._client.get(
            "/api/v1/authorities",
            headers=self._headers(),
        )

    # ---------------------------------------------------------
    # Report Submission & Management
    # ---------------------------------------------------------

    async def submit_report(
        self,
        form_data: Dict[str, Any],
        files: Dict[str, Any],
        custom_headers: Optional[Dict[str, str]] = None,
    ) -> httpx.Response:
        """Submit multipart report."""
        return await self._client.post(
            "/api/v1/reports",
            data=form_data,
            files=files,
            headers=self._headers(custom_headers),
        )

    async def list_reports(
        self,
        status: Optional[str] = None,
        category: Optional[str] = None,
        district: Optional[str] = None,
        search: Optional[str] = None,
        custom_headers: Optional[Dict[str, str]] = None,
    ) -> httpx.Response:
        """List reports with optional filters."""
        params: Dict[str, Any] = {}
        if status:
            params["status"] = status
        if category:
            params["category"] = category
        if district:
            params["district"] = district
        if search:
            params["search"] = search
        return await self._client.get(
            "/api/v1/reports",
            params=params,
            headers=self._headers(custom_headers),
        )

    async def get_report(
        self,
        report_id: str,
        custom_headers: Optional[Dict[str, str]] = None,
    ) -> httpx.Response:
        """Retrieve full details of a single report."""
        return await self._client.get(
            f"/api/v1/reports/{report_id}",
            headers=self._headers(custom_headers),
        )

    async def update_status(
        self,
        report_id: str,
        new_status: str,
        note: Optional[str] = None,
        resolution_photo_url: Optional[str] = None,
        custom_headers: Optional[Dict[str, str]] = None,
    ) -> httpx.Response:
        """Update report status."""
        body: Dict[str, Any] = {"new_status": new_status}
        if note:
            body["note"] = note
        if resolution_photo_url:
            body["resolution_photo_url"] = resolution_photo_url

        return await self._client.patch(
            f"/api/v1/reports/{report_id}/status",
            json=body,
            headers=self._headers(custom_headers),
        )

    async def upvote_report(
        self,
        report_id: str,
        custom_headers: Optional[Dict[str, str]] = None,
    ) -> httpx.Response:
        """Upvote a civic report."""
        return await self._client.post(
            f"/api/v1/reports/{report_id}/upvote",
            headers=self._headers(custom_headers),
        )

    async def get_public_map(
        self,
        category: Optional[str] = None,
        status: Optional[str] = None,
        lat_min: Optional[float] = None,
        lat_max: Optional[float] = None,
        lng_min: Optional[float] = None,
        lng_max: Optional[float] = None,
    ) -> httpx.Response:
        """Fetch GeoJSON public map."""
        params: Dict[str, Any] = {}
        if category:
            params["category"] = category
        if status:
            params["status"] = status
        if lat_min is not None:
            params["lat_min"] = lat_min
        if lat_max is not None:
            params["lat_max"] = lat_max
        if lng_min is not None:
            params["lng_min"] = lng_min
        if lng_max is not None:
            params["lng_max"] = lng_max

        return await self._client.get(
            "/api/v1/reports/map",
            params=params,
        )

    # ---------------------------------------------------------
    # Notifications
    # ---------------------------------------------------------

    async def get_notifications(self) -> httpx.Response:
        """Get notifications for current user."""
        return await self._client.get(
            "/api/v1/notifications",
            headers=self._headers(),
        )

    async def mark_notification_read(self, notification_id: str) -> httpx.Response:
        """Mark notification as read."""
        return await self._client.patch(
            f"/api/v1/notifications/{notification_id}/read",
            headers=self._headers(),
        )

    # ---------------------------------------------------------
    # Admin & Analytics
    # ---------------------------------------------------------

    async def get_admin_dashboard(self) -> httpx.Response:
        """Get admin dashboard KPI summary."""
        return await self._client.get(
            "/api/v1/admin/dashboard",
            headers=self._headers(),
        )

    async def get_admin_kpis(self) -> httpx.Response:
        """Get detailed admin KPI metrics."""
        return await self._client.get(
            "/api/v1/admin/analytics/kpis",
            headers=self._headers(),
        )

    async def get_admin_heatmap(self) -> httpx.Response:
        """Get heatmap coordinates."""
        return await self._client.get(
            "/api/v1/admin/analytics/heatmap",
            headers=self._headers(),
        )

    async def run_sla_check(self) -> httpx.Response:
        """Trigger SLA cron check."""
        return await self._client.post(
            "/api/v1/admin/run-sla-check",
            headers=self._headers(),
        )

    async def run_analytics_snapshot(self) -> httpx.Response:
        """Trigger daily analytics aggregation."""
        return await self._client.post(
            "/api/v1/admin/run-analytics-snapshot",
            headers=self._headers(),
        )

    async def get_analytics_snapshots(self) -> httpx.Response:
        """List historical snapshots."""
        return await self._client.get(
            "/api/v1/admin/analytics/snapshots",
            headers=self._headers(),
        )

    # ---------------------------------------------------------
    # Test Hooks
    # ---------------------------------------------------------

    async def reset_state(self) -> httpx.Response:
        """Reset test environment in-memory state."""
        return await self._client.post("/api/v1/test/reset")

    async def time_travel(self, report_id: str, hours_ago: float) -> httpx.Response:
        """Rewind report timestamps for SLA tests."""
        return await self._client.post(
            "/api/v1/test/time-travel",
            json={"report_id": report_id, "hours_ago": hours_ago},
        )
