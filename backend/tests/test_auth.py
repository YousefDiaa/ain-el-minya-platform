"""Tests for Authentication endpoints (OTP, JWT, Refresh, Logout, Profile)."""
from datetime import datetime, timedelta, timezone
import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.otp import OtpToken
from app.models.users import User


@pytest.mark.asyncio
async def test_request_otp_success(client: AsyncClient, db_session: AsyncSession):
    """Test successful OTP request generates code and records to DB."""
    phone = "+201012345678"
    response = await client.post("/api/v1/auth/request-otp", json={"phone": phone})
    assert response.status_code == 200
    data = response.json()
    assert data["expires_in_seconds"] == 300
    assert "message_ar" in data
    assert "message_en" in data

    # Verify token exists in database
    result = await db_session.execute(
        select(OtpToken).where(OtpToken.phone == phone).order_by(OtpToken.created_at.desc())
    )
    token = result.scalar_one_or_none()
    assert token is not None
    assert len(token.code) == 6
    assert token.used is False


@pytest.mark.asyncio
async def test_verify_otp_new_user_success(client: AsyncClient, db_session: AsyncSession):
    """Test OTP verification creates a new verified citizen user and returns tokens."""
    phone = "+201099887766"
    # 1. Request OTP
    req_resp = await client.post("/api/v1/auth/request-otp", json={"phone": phone})
    assert req_resp.status_code == 200

    # 2. Extract code from database
    result = await db_session.execute(
        select(OtpToken).where(OtpToken.phone == phone).order_by(OtpToken.created_at.desc())
    )
    token_record = result.scalar_one()

    # 3. Verify OTP
    verify_resp = await client.post(
        "/api/v1/auth/verify-otp",
        json={"phone": phone, "code": token_record.code},
    )
    assert verify_resp.status_code == 200
    data = verify_resp.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"
    assert data["user"]["phone"] == phone
    assert data["user"]["role"] == "citizen"
    assert data["user"]["is_verified"] is True

    # 4. Confirm OTP marked used
    await db_session.refresh(token_record)
    assert token_record.used is True


@pytest.mark.asyncio
async def test_verify_otp_invalid_code(client: AsyncClient, db_session: AsyncSession):
    """Test verification with incorrect code returns 400 INVALID_OTP."""
    phone = "+201055554444"
    await client.post("/api/v1/auth/request-otp", json={"phone": phone})

    verify_resp = await client.post(
        "/api/v1/auth/verify-otp",
        json={"phone": phone, "code": "000000"},
    )
    assert verify_resp.status_code == 400
    detail = verify_resp.json()["detail"]
    assert detail["code"] == "INVALID_OTP"


@pytest.mark.asyncio
async def test_verify_otp_expired_code(client: AsyncClient, db_session: AsyncSession):
    """Test expired OTP is rejected."""
    phone = "+201011112222"
    expired_token = OtpToken(
        phone=phone,
        code="987654",
        purpose="login",
        expires_at=datetime.now(timezone.utc) - timedelta(minutes=10),
        used=False,
    )
    db_session.add(expired_token)
    await db_session.commit()

    verify_resp = await client.post(
        "/api/v1/auth/verify-otp",
        json={"phone": phone, "code": "987654"},
    )
    assert verify_resp.status_code == 400
    assert verify_resp.json()["detail"]["code"] == "INVALID_OTP"


@pytest.mark.asyncio
async def test_verify_otp_reuse_rejected(client: AsyncClient, db_session: AsyncSession):
    """Test that a used OTP cannot be verified a second time."""
    phone = "+201077778888"
    await client.post("/api/v1/auth/request-otp", json={"phone": phone})
    result = await db_session.execute(
        select(OtpToken).where(OtpToken.phone == phone).order_by(OtpToken.created_at.desc())
    )
    token = result.scalar_one()

    # First attempt: succeeds
    res1 = await client.post("/api/v1/auth/verify-otp", json={"phone": phone, "code": token.code})
    assert res1.status_code == 200

    # Second attempt: fails
    res2 = await client.post("/api/v1/auth/verify-otp", json={"phone": phone, "code": token.code})
    assert res2.status_code == 400
    assert res2.json()["detail"]["code"] == "INVALID_OTP"


@pytest.mark.asyncio
async def test_verify_otp_banned_user_forbidden(client: AsyncClient, db_session: AsyncSession):
    """Test that banned user account is rejected upon OTP verification."""
    phone = "+201033332222"
    banned = User(
        phone=phone,
        role="citizen",
        is_verified=True,
        is_banned=True,
        ban_reason="Fraudulent submissions",
    )
    db_session.add(banned)
    await db_session.commit()

    await client.post("/api/v1/auth/request-otp", json={"phone": phone})
    result = await db_session.execute(
        select(OtpToken).where(OtpToken.phone == phone).order_by(OtpToken.created_at.desc())
    )
    token = result.scalar_one()

    res = await client.post("/api/v1/auth/verify-otp", json={"phone": phone, "code": token.code})
    assert res.status_code == 403
    detail = res.json()["detail"]
    assert detail["code"] == "USER_BANNED"
    assert detail["ban_reason"] == "Fraudulent submissions"


@pytest.mark.asyncio
async def test_token_refresh_workflow(client: AsyncClient, db_session: AsyncSession):
    """Test refreshing an access token using a valid refresh token."""
    phone = "+201044443333"
    await client.post("/api/v1/auth/request-otp", json={"phone": phone})
    result = await db_session.execute(
        select(OtpToken).where(OtpToken.phone == phone).order_by(OtpToken.created_at.desc())
    )
    token = result.scalar_one()
    auth_resp = await client.post(
        "/api/v1/auth/verify-otp",
        json={"phone": phone, "code": token.code},
    )
    refresh_token = auth_resp.json()["refresh_token"]

    # Refresh token endpoint
    refresh_resp = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": refresh_token},
    )
    assert refresh_resp.status_code == 200
    data = refresh_resp.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_token_refresh_invalid_token(client: AsyncClient):
    """Test refresh endpoint with invalid token returns 401."""
    resp = await client.post("/api/v1/auth/refresh", json={"refresh_token": "invalid.fake.token"})
    assert resp.status_code == 401
    assert resp.json()["detail"]["code"] == "INVALID_REFRESH_TOKEN"


@pytest.mark.asyncio
async def test_logout_endpoint(client: AsyncClient, citizen_headers: dict):
    """Test logout endpoint succeeds with authenticated user."""
    resp = await client.delete("/api/v1/auth/logout", headers=citizen_headers)
    assert resp.status_code == 200
    assert "message_ar" in resp.json()
    assert "message_en" in resp.json()


@pytest.mark.asyncio
async def test_logout_unauthenticated(client: AsyncClient):
    """Test logout fails without auth credentials."""
    resp = await client.delete("/api/v1/auth/logout")
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_user_me_profile_and_update(client: AsyncClient, citizen_headers: dict):
    """Test viewing and updating current user profile."""
    # 1. View profile
    view_resp = await client.get("/api/v1/users/me", headers=citizen_headers)
    assert view_resp.status_code == 200
    assert view_resp.json()["role"] == "citizen"

    # 2. Update profile
    update_resp = await client.patch(
        "/api/v1/users/me",
        headers=citizen_headers,
        json={"name_ar": "أحمد محمود", "name_en": "Ahmed Mahmoud"},
    )
    assert update_resp.status_code == 200
    assert update_resp.json()["name_ar"] == "أحمد محمود"
    assert update_resp.json()["name_en"] == "Ahmed Mahmoud"


@pytest.mark.asyncio
async def test_demo_otp_only_for_allowlisted_phone(client: AsyncClient, monkeypatch):
    """DEMO_OTP_CODE works for a listed test phone and never for a real one."""
    from app.core.config import settings

    monkeypatch.setattr(settings, "APP_ENV", "production")
    monkeypatch.setattr(settings, "DEMO_OTP_CODE", "424242")
    monkeypatch.setattr(settings, "DEMO_OTP_PHONES", "+201000000000, 01000000001")

    listed = await client.post(
        "/api/v1/auth/verify-otp",
        json={"phone": "+201000000000", "code": "424242"},
    )
    assert listed.status_code == 200

    unlisted = await client.post(
        "/api/v1/auth/verify-otp",
        json={"phone": "+201234567890", "code": "424242"},
    )
    assert unlisted.status_code == 400
    assert unlisted.json()["detail"]["code"] == "INVALID_OTP"


@pytest.mark.asyncio
async def test_demo_otp_disabled_when_no_allowlist(client: AsyncClient, monkeypatch):
    """With an empty allowlist the demo code is refused even if it is set."""
    from app.core.config import settings

    monkeypatch.setattr(settings, "APP_ENV", "production")
    monkeypatch.setattr(settings, "DEMO_OTP_CODE", "424242")
    monkeypatch.setattr(settings, "DEMO_OTP_PHONES", "")

    response = await client.post(
        "/api/v1/auth/verify-otp",
        json={"phone": "+201000000000", "code": "424242"},
    )
    assert response.status_code == 400
