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
async def test_verify_otp_new_phone_requires_registration(
    client: AsyncClient, db_session: AsyncSession
):
    """A phone with no account gets a registration token, not a session."""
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
    assert data["requires_registration"] is True
    assert data["access_token"] is None
    assert data["registration_token"]

    # 4. No account was created yet
    result = await db_session.execute(select(User).where(User.phone == phone))
    assert result.scalar_one_or_none() is None

    # 5. Confirm OTP marked used
    await db_session.refresh(token_record)
    assert token_record.used is True


@pytest.mark.asyncio
async def test_register_creates_citizen_after_otp(client: AsyncClient, db_session: AsyncSession):
    """Completing signup creates a verified citizen and returns tokens."""
    phone = "+201099887755"
    await client.post("/api/v1/auth/request-otp", json={"phone": phone})
    result = await db_session.execute(
        select(OtpToken).where(OtpToken.phone == phone).order_by(OtpToken.created_at.desc())
    )
    token_record = result.scalar_one()

    verify_resp = await client.post(
        "/api/v1/auth/verify-otp",
        json={"phone": phone, "code": token_record.code},
    )
    registration_token = verify_resp.json()["registration_token"]

    register_resp = await client.post(
        "/api/v1/auth/register",
        json={
            "registration_token": registration_token,
            "name_ar": "محمد أحمد",
            "email": "mohamed.test@example.com",
        },
    )
    assert register_resp.status_code == 201
    data = register_resp.json()
    assert data["access_token"]
    assert data["user"]["phone"] == phone
    assert data["user"]["role"] == "citizen"
    assert data["user"]["is_verified"] is True

    # Signing up twice is refused
    again = await client.post(
        "/api/v1/auth/register",
        json={"registration_token": registration_token, "name_ar": "محمد أحمد"},
    )
    assert again.status_code == 409


@pytest.mark.asyncio
async def test_register_rejects_invalid_token(client: AsyncClient):
    """A made-up registration token cannot create an account."""
    response = await client.post(
        "/api/v1/auth/register",
        json={"registration_token": "not-a-real-token", "name_ar": "اسم"},
    )
    assert response.status_code == 400
    assert response.json()["detail"]["code"] == "REGISTRATION_TOKEN_INVALID"


@pytest.mark.asyncio
async def test_admin_login_email_password(client: AsyncClient, db_session: AsyncSession):
    """Staff sign in with email + password; wrong password and citizens are refused."""
    from app.core.security import get_password_hash

    admin = User(
        phone="+201000000099",
        email="admin.test@example.com",
        name_ar="مسؤول النظام",
        role="super_admin",
        is_verified=True,
        is_banned=False,
        password_hash=get_password_hash("Correct-Horse-Battery-9"),
    )
    citizen = User(
        phone="+201000000098",
        email="citizen.test@example.com",
        role="citizen",
        is_verified=True,
        is_banned=False,
        password_hash=get_password_hash("Correct-Horse-Battery-9"),
    )
    db_session.add_all([admin, citizen])
    await db_session.commit()

    ok = await client.post(
        "/api/v1/auth/admin/login",
        json={"email": "admin.test@example.com", "password": "Correct-Horse-Battery-9"},
    )
    assert ok.status_code == 200
    assert ok.json()["access_token"]

    wrong = await client.post(
        "/api/v1/auth/admin/login",
        json={"email": "admin.test@example.com", "password": "wrong-password-1"},
    )
    assert wrong.status_code == 401
    assert wrong.json()["detail"]["code"] == "INVALID_CREDENTIALS"

    unknown = await client.post(
        "/api/v1/auth/admin/login",
        json={"email": "nobody@example.com", "password": "Correct-Horse-Battery-9"},
    )
    assert unknown.status_code == 401

    not_staff = await client.post(
        "/api/v1/auth/admin/login",
        json={"email": "citizen.test@example.com", "password": "Correct-Horse-Battery-9"},
    )
    assert not_staff.status_code == 403
    assert not_staff.json()["detail"]["code"] == "NOT_STAFF"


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
    # A new phone completes signup before it holds a session.
    register_resp = await client.post(
        "/api/v1/auth/register",
        json={
            "registration_token": auth_resp.json()["registration_token"],
            "name_ar": "مواطن تجريبي",
        },
    )
    assert register_resp.status_code == 201
    refresh_token = register_resp.json()["refresh_token"]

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


@pytest.mark.asyncio
async def test_demo_otp_accepts_local_phone_format(client: AsyncClient, monkeypatch):
    """The allowlist matches however the number is typed (01000000001 or +20100000001)."""
    from app.core.config import settings

    monkeypatch.setattr(settings, "APP_ENV", "production")
    monkeypatch.setattr(settings, "DEMO_OTP_CODE", "424242")
    monkeypatch.setattr(settings, "DEMO_OTP_PHONES", "+201000000001")

    for typed in ("01000000001", "+201000000001"):
        resp = await client.post(
            "/api/v1/auth/verify-otp", json={"phone": typed, "code": "424242"}
        )
        assert resp.status_code == 200, f"{typed} was refused"
        assert resp.json()["access_token"]


@pytest.mark.asyncio
async def test_phone_variants_cover_local_and_e164():
    """Account lookup must find the same row whatever form the number is typed in."""
    from app.api.v1.auth import _normalize_phone, _phone_variants

    assert _normalize_phone("01000000001") == "+201000000001"
    assert _normalize_phone("+201000000001") == "+201000000001"
    assert _normalize_phone("00201000000001") == "+201000000001"

    variants = _phone_variants("01000000001")
    assert "01000000001" in variants
    assert "+201000000001" in variants


@pytest.mark.asyncio
async def test_admin_login_locks_out_after_repeated_failures(client: AsyncClient):
    """Five wrong passwords lock the account out even with the limiter disabled."""
    codes = []
    for _ in range(7):
        r = await client.post(
            "/api/v1/auth/admin/login",
            json={"email": "locked@example.com", "password": "wrong-password-1"},
        )
        codes.append(r.status_code)
    assert codes[:5] == [401] * 5, codes
    assert 429 in codes[5:], codes
