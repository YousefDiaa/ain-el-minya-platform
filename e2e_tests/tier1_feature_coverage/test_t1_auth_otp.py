"""Tier 1: Feature Coverage — F01 (OTP Request & Rate Limiting) & F02 (OTP Verify & JWT).

Specifications:
- ORIGINAL_REQUEST.md R1
- Master Spec §4.2, §8.2, §12.1
"""
from __future__ import annotations

import pytest
from e2e_tests.helpers.api_client import AinElMinyaClient


@pytest.mark.asyncio
class TestFeature01PhoneOtpRequest:
    """F01: Phone OTP Request and Anti-Spam Rate Limiting."""

    async def test_successful_otp_request_valid_egyptian_phone(
        self, unauth_client: AinElMinyaClient
    ):
        """Verify successful OTP dispatch to valid Egyptian mobile number."""
        resp = await unauth_client.request_otp(phone="+201099887766")
        assert resp.status_code == 200
        data = resp.json()
        assert data["message"] == "OTP sent successfully"
        assert data["phone"] == "+201099887766"
        assert data["expires_in_seconds"] == 300

    async def test_otp_request_with_register_purpose(
        self, unauth_client: AinElMinyaClient
    ):
        """Verify OTP request with registration purpose parameter."""
        resp = await unauth_client.request_otp(
            phone="+201122334455", purpose="register"
        )
        assert resp.status_code == 200
        assert resp.json()["phone"] == "+201122334455"

    async def test_otp_request_with_login_purpose(
        self, unauth_client: AinElMinyaClient
    ):
        """Verify OTP request with login purpose parameter."""
        resp = await unauth_client.request_otp(
            phone="+201233445566", purpose="login"
        )
        assert resp.status_code == 200
        assert resp.json()["phone"] == "+201233445566"

    async def test_invalid_phone_format_rejected(
        self, unauth_client: AinElMinyaClient
    ):
        """Verify invalid or incomplete phone number strings are rejected with 422."""
        resp = await unauth_client.request_otp(phone="123")
        assert resp.status_code == 422

    async def test_otp_rate_limiting_enforcement(
        self, unauth_client: AinElMinyaClient
    ):
        """Verify maximum 5 OTP requests per phone per hour (6th rejected with 429)."""
        phone = "+201055554444"
        for i in range(5):
            resp = await unauth_client.request_otp(phone=phone)
            assert resp.status_code == 200, f"Request {i+1} failed unexpectedly"

        # 6th request within the same hour window must trigger 429 Too Many Requests
        rate_limited_resp = await unauth_client.request_otp(phone=phone)
        assert rate_limited_resp.status_code == 429
        assert "Rate limit exceeded" in rate_limited_resp.json()["detail"]


@pytest.mark.asyncio
class TestFeature02OtpVerificationAndJwt:
    """F02: OTP Verification and JWT Access/Refresh Token Issuance."""

    async def test_successful_otp_verification_returns_tokens(
        self, unauth_client: AinElMinyaClient
    ):
        """Verify valid OTP code returns JWT access and refresh tokens."""
        phone = "+201077778888"
        req_resp = await unauth_client.request_otp(phone=phone)
        assert req_resp.status_code == 200

        verify_resp = await unauth_client.verify_otp(phone=phone, code="123456")
        assert verify_resp.status_code == 200
        data = verify_resp.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"
        assert len(data["access_token"].split(".")) == 3

    async def test_otp_verification_token_expiration_metadata(
        self, unauth_client: AinElMinyaClient
    ):
        """Verify returned payload contains 30-minute expiration indication."""
        phone = "+201077778889"
        await unauth_client.request_otp(phone=phone)
        verify_resp = await unauth_client.verify_otp(phone=phone, code="123456")
        assert verify_resp.status_code == 200
        data = verify_resp.json()
        assert data["expires_in"] == 1800  # 30 minutes in seconds

    async def test_new_phone_provisions_citizen_account(
        self, unauth_client: AinElMinyaClient
    ):
        """Verify first-time phone OTP verification provisions a new citizen profile."""
        phone = "+201099990001"
        await unauth_client.request_otp(phone=phone)
        resp = await unauth_client.verify_otp(phone=phone, code="123456")
        assert resp.status_code == 200
        user = resp.json()["user"]
        assert user["phone"] == phone
        assert user["role"] == "citizen"
        assert user["is_verified"] is True

    async def test_incorrect_otp_code_rejected(
        self, unauth_client: AinElMinyaClient
    ):
        """Verify incorrect OTP code returns 400 Bad Request."""
        phone = "+201099990002"
        await unauth_client.request_otp(phone=phone)
        resp = await unauth_client.verify_otp(phone=phone, code="999999")
        assert resp.status_code == 400
        assert "Invalid OTP code" in resp.json()["detail"]

    async def test_reusing_used_otp_code_rejected(
        self, unauth_client: AinElMinyaClient
    ):
        """Verify single-use OTP cannot be re-verified once marked used."""
        phone = "+201099990003"
        await unauth_client.request_otp(phone=phone)
        # First verification succeeds
        first_resp = await unauth_client.verify_otp(phone=phone, code="123456")
        assert first_resp.status_code == 200

        # Second verification with same code fails
        second_resp = await unauth_client.verify_otp(phone=phone, code="123456")
        assert second_resp.status_code == 400
