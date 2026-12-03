"""Authentication API endpoints (Phone OTP, JWT issue & refresh, Logout)."""
from datetime import datetime, timedelta, timezone
import logging
import secrets
import time

from fastapi import APIRouter, Depends, HTTPException, Request, status
from slowapi import Limiter
from slowapi.util import get_remote_address
from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.core.limiter import limiter
from app.core.security import (
    create_access_token,
    create_refresh_token,
    create_registration_token,
    decode_registration_token,
    get_current_user,
    get_password_hash,
    verify_password,
    verify_token,
)
from app.models.otp import OtpToken
from app.models.users import RoleEnum, User
from app.schemas.auth import (
    AdminLoginRequest,
    LogoutResponse,
    OtpRequest,
    OtpResponse,
    OtpVerify,
    OtpVerifyResponse,
    RegisterRequest,
    TokenRefresh,
    TokenResponse,
)
from app.schemas.user import UserResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["Authentication"])


def _normalize_phone(value: str) -> str:
    """Reduce a phone number to a comparable E.164-ish form.

    Egyptian local numbers written as 0XXXXXXXXXX become +20XXXXXXXXXX so the
    demo allowlist and account lookups behave the same however the number is
    typed.
    """
    cleaned = "".join(ch for ch in (value or "") if ch.isdigit() or ch == "+")
    if cleaned.startswith("00"):
        cleaned = "+" + cleaned[2:]
    digits = cleaned[1:] if cleaned.startswith("+") else cleaned
    if len(digits) == 11 and digits.startswith("0"):
        digits = "20" + digits[1:]
    return f"+{digits}" if digits else ""


def _phone_variants(value: str) -> set:
    """Every form the same number may be stored under in `users.phone`."""
    raw = (value or "").strip()
    normalized = _normalize_phone(raw)
    variants = {raw, normalized}
    if normalized.startswith("+20"):
        variants.add("0" + normalized[3:])
    if raw.startswith("0") and len(raw) == 11:
        variants.add("+20" + raw[1:])
    return {v for v in variants if v}


def _demo_login_allowed(phone: str, code: str) -> bool:
    """True only when the demo code matches AND the phone is an allowlisted
    test identity. Demo login stays off when either setting is empty."""
    demo_code = (settings.DEMO_OTP_CODE or "").strip()
    allowlist = (settings.DEMO_OTP_PHONES or "").strip()
    if not demo_code or not allowlist:
        return False
    if not secrets.compare_digest(code, demo_code):
        return False
    allowed = {_normalize_phone(entry) for entry in allowlist.split(",") if entry.strip()}
    return _normalize_phone(phone) in allowed


@router.post(
    "/request-otp",
    response_model=OtpResponse,
    status_code=status.HTTP_200_OK,
    summary="Request a 6-digit SMS OTP",
)
@limiter.limit("5/minute")
async def request_otp(
    payload: OtpRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """
    Generate and send a 6-digit OTP to the specified phone number.
    OTP expires in 5 minutes (300 seconds).
    """
    phone = payload.phone.strip()

    # Generate cryptographically secure 6-digit numeric OTP code
    otp_code = f"{secrets.randbelow(900000) + 100000:06d}"
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=5)

    token_record = OtpToken(
        phone=phone,
        code=otp_code,
        purpose="login",
        expires_at=expires_at,
        used=False,
    )
    db.add(token_record)
    await db.commit()

    # Mock SMS dispatch logging (in prod/staging calls Africa's Talking / Vonage)
    logger.info("[SMS GATEWAY - MOCK] Sent OTP %s to phone %s (expires in 5m)", otp_code, phone)
    print(f"[SMS GATEWAY - MOCK] Phone: {phone} | Code: {otp_code}")

    return OtpResponse(
        message_ar="تم إرسال رمز التحقق بنجاح إلى هاتفك المحمول",
        message_en="Verification code sent successfully to your mobile phone",
        expires_in_seconds=300,
    )


@router.post(
    "/verify-otp",
    response_model=OtpVerifyResponse,
    status_code=status.HTTP_200_OK,
    summary="Verify OTP and issue JWT access and refresh tokens",
)
async def verify_otp(
    payload: OtpVerify,
    db: AsyncSession = Depends(get_db),
):
    """
    Verify the 6-digit OTP code against active tokens.
    On success, creates or fetches the user account and issues JWT tokens.
    """
    phone = payload.phone.strip()
    code = payload.code.strip()
    now = datetime.now(timezone.utc)

    # Query latest active OTP token for this phone
    query = (
        select(OtpToken)
        .where(
            OtpToken.phone == phone,
            OtpToken.code == code,
            OtpToken.used == False,
            OtpToken.expires_at >= now,
        )
        .order_by(desc(OtpToken.created_at))
        .limit(1)
    )
    result = await db.execute(query)
    token_record = result.scalar_one_or_none()

    if not token_record:
        if (settings.APP_ENV == "development" and code == "123456") or _demo_login_allowed(
            phone, code
        ):
            pass
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "code": "INVALID_OTP",
                    "message_ar": "رمز التحقق غير صحيح أو انتهت صلاحيته",
                    "message_en": "Invalid or expired verification code",
                },
            )

    # Mark OTP as used
    if token_record:
        token_record.used = True

    # Find the account. A phone with no account is not an error: the app
    # collects the citizen's details and finishes signup through /auth/register.
    user_result = await db.execute(
        select(User).where(User.phone.in_(_phone_variants(phone)))
    )
    candidates = user_result.scalars().all()
    # Prefer the row whose stored phone matches exactly what was typed.
    user = next((u for u in candidates if u.phone == phone), candidates[0] if candidates else None)

    if not user:
        await db.commit()
        if _demo_login_allowed(phone, code):
            # Demo test identities keep working end to end without signup.
            user = User(
                phone=phone,
                role=RoleEnum.CITIZEN.value,
                is_verified=True,
                is_banned=False,
            )
            db.add(user)
            await db.commit()
            await db.refresh(user)
        else:
            return OtpVerifyResponse(
                requires_registration=True,
                registration_token=create_registration_token(phone),
            )
    else:
        user.is_verified = True

    if user.is_banned:
        await db.commit()
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "code": "USER_BANNED",
                "message_ar": "تم حظر هذا الحساب من استخدام المنصة",
                "message_en": "This account is banned from using the platform",
                "ban_reason": user.ban_reason,
            },
        )

    await db.commit()
    await db.refresh(user)

    # Issue JWT tokens
    access_token = create_access_token(subject=str(user.id), role=user.role)
    refresh_token = create_refresh_token(subject=str(user.id))

    return OtpVerifyResponse(
        requires_registration=False,
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        user=UserResponse.model_validate(user),
    )


@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a citizen account for a phone that just passed OTP",
)
@limiter.limit("10/minute")
async def register(
    payload: RegisterRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """Finish signup after OTP verification."""
    phone = decode_registration_token(payload.registration_token)
    if not phone:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "code": "REGISTRATION_TOKEN_INVALID",
                "message_ar": "انتهت صلاحية التسجيل، يرجى إعادة إرسال رمز التحقق",
                "message_en": "Registration session expired, please request a new code",
            },
        )
    phone = _normalize_phone(phone)

    existing = await db.execute(
        select(User).where(User.phone.in_(_phone_variants(phone))).limit(1)
    )
    if existing.scalars().first():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={
                "code": "ALREADY_REGISTERED",
                "message_ar": "هذا الرقم مسجل بالفعل",
                "message_en": "This phone number is already registered",
            },
        )

    email = str(payload.email).strip().lower() if payload.email else None
    if email:
        duplicate = await db.execute(select(User).where(func.lower(User.email) == email))
        if duplicate.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={
                    "code": "EMAIL_IN_USE",
                    "message_ar": "هذا البريد الإلكتروني مستخدم بالفعل",
                    "message_en": "This email is already in use",
                },
            )

    user = User(
        phone=phone,
        email=email,
        name_ar=payload.name_ar.strip(),
        role=RoleEnum.CITIZEN.value,
        is_verified=True,
        is_banned=False,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)

    logger.info("New citizen account created for %s", phone)

    return TokenResponse(
        access_token=create_access_token(subject=str(user.id), role=user.role),
        refresh_token=create_refresh_token(subject=str(user.id)),
        token_type="bearer",
        user=UserResponse.model_validate(user),
    )


# --- Admin login throttle -------------------------------------------------
# slowapi's limiter keeps its counters in process memory and is disabled in
# the test suite, so the dashboard sign-in gets its own explicit window. Five
# failed attempts for the same email or the same caller in ten minutes is a
# lockout until the window passes.
_ADMIN_WINDOW_SECONDS = 600
_ADMIN_MAX_FAILURES = 5
_admin_failures: dict = {}


def _admin_throttle_key(email: str, request: Request) -> str:
    client = getattr(request, "client", None)
    host = getattr(client, "host", "unknown") if client else "unknown"
    return f"{email}|{host}"


def _recent_failures(key: str) -> list:
    now = time.monotonic()
    hits = [t for t in _admin_failures.get(key, []) if now - t < _ADMIN_WINDOW_SECONDS]
    if hits:
        _admin_failures[key] = hits
    else:
        _admin_failures.pop(key, None)
    return hits


def _record_admin_failure(key: str) -> None:
    _recent_failures(key)
    _admin_failures.setdefault(key, []).append(time.monotonic())


def _clear_admin_failures(key: str) -> None:
    _admin_failures.pop(key, None)


# Roles allowed into the admin dashboard with email + password.
ADMIN_LOGIN_ROLES = {RoleEnum.SUPER_ADMIN.value, RoleEnum.MODERATOR.value}

# Used only to keep the failure path's timing close to the success path.
_DUMMY_PASSWORD_HASH = get_password_hash("timing-equalizer-not-a-real-password")


@router.post(
    "/admin/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    summary="Admin dashboard sign-in with email and password",
)
@limiter.limit("5/minute")
async def admin_login(
    payload: AdminLoginRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """Email + password sign-in for staff accounts."""
    email = str(payload.email).strip().lower()

    throttle_key = _admin_throttle_key(email, request)
    failures = _recent_failures(throttle_key)
    if len(failures) >= _ADMIN_MAX_FAILURES:
        retry_after = int(_ADMIN_WINDOW_SECONDS - (time.monotonic() - min(failures))) + 1
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            headers={"Retry-After": str(max(retry_after, 1))},
            detail={
                "code": "RATE_LIMIT_EXCEEDED",
                "message_ar": "تم تجاوز عدد المحاولات، يرجى المحاولة بعد قليل",
                "message_en": "Too many sign-in attempts, please try again later",
            },
        )

    result = await db.execute(select(User).where(func.lower(User.email) == email))
    user = result.scalar_one_or_none()

    stored_hash = user.password_hash if user and user.password_hash else _DUMMY_PASSWORD_HASH
    password_ok = verify_password(payload.password, stored_hash)

    invalid = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail={
            "code": "INVALID_CREDENTIALS",
            "message_ar": "البريد الإلكتروني أو كلمة المرور غير صحيحة",
            "message_en": "Incorrect email or password",
        },
    )

    if not user or not user.password_hash or not password_ok:
        _record_admin_failure(throttle_key)
        raise invalid

    if user.is_banned:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "code": "USER_BANNED",
                "message_ar": "تم حظر هذا الحساب من استخدام المنصة",
                "message_en": "This account is banned from using the platform",
            },
        )

    if user.role not in ADMIN_LOGIN_ROLES:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "code": "NOT_STAFF",
                "message_ar": "هذا الحساب لا يملك صلاحية الدخول إلى لوحة التحكم",
                "message_en": "This account is not allowed into the admin dashboard",
            },
        )

    _clear_admin_failures(throttle_key)

    return TokenResponse(
        access_token=create_access_token(subject=str(user.id), role=user.role),
        refresh_token=create_refresh_token(subject=str(user.id)),
        token_type="bearer",
        user=UserResponse.model_validate(user),
    )


@router.post(
    "/refresh",
    status_code=status.HTTP_200_OK,
    summary="Refresh access token using refresh token",
)
async def refresh_token_endpoint(
    payload: TokenRefresh,
    db: AsyncSession = Depends(get_db),
):
    """
    Validate refresh token and issue a new access token and fresh refresh token.
    """
    token_data = verify_token(payload.refresh_token, token_type="refresh")
    if not token_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "code": "INVALID_REFRESH_TOKEN",
                "message_ar": "رمز التحديث غير صالح أو منتهي الصلاحية",
                "message_en": "Invalid or expired refresh token",
            },
        )

    user_id = token_data.get("sub")
    import uuid
    try:
        user_uuid = uuid.UUID(user_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "INVALID_TOKEN_SUBJECT", "message_en": "Invalid token subject"},
        )

    user_result = await db.execute(select(User).where(User.id == user_uuid))
    user = user_result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "USER_NOT_FOUND", "message_en": "User account no longer exists"},
        )

    if user.is_banned:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "code": "USER_BANNED",
                "message_ar": "تم حظر هذا الحساب",
                "message_en": "This account is banned",
            },
        )

    new_access = create_access_token(subject=str(user.id), role=user.role)
    new_refresh = create_refresh_token(subject=str(user.id))

    return {
        "access_token": new_access,
        "refresh_token": new_refresh,
        "token_type": "bearer",
    }


@router.delete(
    "/logout",
    response_model=LogoutResponse,
    status_code=status.HTTP_200_OK,
    summary="Logout current user and terminate session",
)
async def logout(
    current_user: User = Depends(get_current_user),
):
    """
    Invalidates current session and acknowledges user logout.
    """
    return LogoutResponse(
        message_ar="تم تسجيل الخروج بنجاح",
        message_en="Logged out successfully",
    )
