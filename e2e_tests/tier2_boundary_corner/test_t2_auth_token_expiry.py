"""Tier 2: Boundary & Corner Cases — JWT Token Expiry, Malformation, and Replay Defense.

Tests security boundaries of authentication tokens, signature verification,
token type enforcement, revocation tracking, and account ban enforcement.
"""
from __future__ import annotations

import copy
from datetime import datetime, timedelta, timezone

import pytest

from e2e_tests.helpers.api_client import AinElMinyaClient
from e2e_tests.helpers.contract_mock_app import (
    create_jwt_token,
    state,
)
from e2e_tests.helpers.data_generators import SEED_USERS


@pytest.mark.asyncio
class TestTier2AuthTokenExpiryAndSecurity:
    """Authentication token security boundaries and failure mode testing."""

    async def test_malformed_jwt_missing_dots_rejected(
        self, unauth_client: AinElMinyaClient
    ):
        """Format Boundary: Single-dot token (missing signature component) rejected with 401."""
        client = unauth_client.clone(
            access_token="headerb64.payloadb64",
        )
        try:
            resp = await client.get_notifications()
            assert resp.status_code == 401
        finally:
            await client.aclose()

    async def test_malformed_jwt_extra_dots_rejected(
        self, unauth_client: AinElMinyaClient
    ):
        """Format Boundary: Token with 4 parts instead of 3 rejected with 401."""
        client = unauth_client.clone(
            access_token="part1.part2.part3.part4",
        )
        try:
            resp = await client.get_notifications()
            assert resp.status_code == 401
        finally:
            await client.aclose()

    async def test_tampered_jwt_signature_rejected(
        self, citizen_client: AinElMinyaClient
    ):
        """Cryptographic Boundary: Tampered signature characters rejected with 401."""
        token = citizen_client.access_token
        parts = token.split(".")
        # Invert last character of signature part
        bad_sig = parts[2][:-1] + ("0" if parts[2][-1] != "0" else "1")
        corrupted_token = f"{parts[0]}.{parts[1]}.{bad_sig}"

        client = citizen_client.clone(
            access_token=corrupted_token,
        )
        try:
            resp = await client.get_notifications()
            assert resp.status_code == 401
        finally:
            await client.aclose()

    async def test_token_signed_with_wrong_secret_key_rejected(
        self, citizen_client: AinElMinyaClient
    ):
        """Cryptographic Boundary: Token forged using an arbitrary foreign HMAC secret."""
        user = SEED_USERS["citizen"]
        forged_token = create_jwt_token(
            {"sub": user["id"], "role": user["role"], "type": "access"},
            secret="unauthorized_foreign_secret_key_99999",
        )
        client = citizen_client.clone(
            access_token=forged_token,
        )
        try:
            resp = await client.get_notifications()
            assert resp.status_code == 401
        finally:
            await client.aclose()

    async def test_expired_jwt_access_token_rejected(
        self, citizen_client: AinElMinyaClient
    ):
        """Expiration Boundary: Access token with exp in the past rejected with 401."""
        user = SEED_USERS["citizen"]
        past_exp = (datetime.now(timezone.utc) - timedelta(minutes=5)).timestamp()
        expired_token = create_jwt_token({
            "sub": user["id"],
            "role": user["role"],
            "type": "access",
            "exp": past_exp,
        })

        client = citizen_client.clone(
            access_token=expired_token,
        )
        try:
            resp = await client.get_notifications()
            assert resp.status_code == 401
            assert "expired" in resp.json()["detail"].lower()
        finally:
            await client.aclose()

    async def test_access_token_rejected_on_refresh_endpoint(
        self, unauth_client: AinElMinyaClient
    ):
        """Token Type Boundary: Access token cannot masquerade as refresh token on /auth/refresh."""
        await unauth_client.request_otp(phone="+201088881111")
        auth_data = (await unauth_client.verify_otp(phone="+201088881111", code="123456")).json()
        access_token = auth_data["access_token"]

        # Attempt to refresh using access token
        refresh_resp = await unauth_client.refresh_auth_token(refresh_token=access_token)
        assert refresh_resp.status_code == 401
        assert "not a refresh token" in refresh_resp.json()["detail"]

    async def test_missing_authorization_header_rejected(
        self, unauth_client: AinElMinyaClient
    ):
        """Auth Requirement: Protected endpoints accessed with zero authorization header."""
        resp = await unauth_client.get_notifications()
        assert resp.status_code == 401

    async def test_non_bearer_auth_scheme_rejected(
        self, unauth_client: AinElMinyaClient
    ):
        """Auth Scheme: Basic authentication scheme rejected when Bearer is required."""
        resp = await unauth_client.list_reports(
            custom_headers={"Authorization": "Basic dXNlcjpwYXNz"}
        )
        assert resp.status_code == 401

    async def test_empty_bearer_token_string_rejected(
        self, unauth_client: AinElMinyaClient
    ):
        """Format Boundary: 'Bearer ' with blank whitespace string rejected."""
        resp = await unauth_client.list_reports(
            custom_headers={"Authorization": "Bearer "}
        )
        assert resp.status_code == 401

    async def test_revoked_refresh_token_after_logout_cannot_refresh(
        self, unauth_client: AinElMinyaClient
    ):
        """Replay Attack Defense: Refresh token revoked during logout cannot be refreshed."""
        await unauth_client.request_otp(phone="+201088882222")
        auth_data = (await unauth_client.verify_otp(phone="+201088882222", code="123456")).json()
        ref_tok = auth_data["refresh_token"]

        # Logout
        await unauth_client.logout()

        # Attempt to use old refresh token
        resp = await unauth_client.refresh_auth_token(refresh_token=ref_tok)
        assert resp.status_code == 401

    async def test_banned_user_rejected_with_403(
        self, citizen_client: AinElMinyaClient
    ):
        """Account Lifecycle: Banned user account immediately blocked with 403 Forbidden."""
        user = SEED_USERS["citizen"]
        is_in_memory_state = hasattr(state, "users") and user["id"] in state.users
        if is_in_memory_state:
            state.users[user["id"]]["is_banned"] = True

        try:
            resp = await citizen_client.get_notifications()
            assert resp.status_code == 403
            assert "banned" in resp.json()["detail"].lower()
        finally:
            if is_in_memory_state:
                state.users[user["id"]]["is_banned"] = False

    async def test_otp_phone_with_whitespace_sanitized(
        self, unauth_client: AinElMinyaClient
    ):
        """Input Sanitization: Leading/trailing whitespace in phone numbers trimmed."""
        resp = await unauth_client.request_otp(phone="  +201088883333  ")
        assert resp.status_code == 200
        assert resp.json()["phone"] == "+201088883333"

    async def test_otp_code_with_whitespace_sanitized(
        self, unauth_client: AinElMinyaClient
    ):
        """Input Sanitization: Leading/trailing whitespace in OTP code trimmed."""
        phone = "+201088883334"
        await unauth_client.request_otp(phone=phone)
        verify_resp = await unauth_client.verify_otp(phone=phone, code="  123456  ")
        assert verify_resp.status_code == 200

    async def test_deleted_or_non_existent_user_id_in_valid_token_rejected(
        self, unauth_client: AinElMinyaClient
    ):
        """Orphan Token: Validly signed token for a non-existent UUID rejected."""
        ghost_token = create_jwt_token({
            "sub": "99999999-9999-4999-8999-999999999999",
            "role": "citizen",
            "type": "access",
        })
        client = unauth_client.clone(
            access_token=ghost_token,
        )
        try:
            resp = await client.get_notifications()
            assert resp.status_code == 401
            assert "not found" in resp.json()["detail"].lower()
        finally:
            await client.aclose()
