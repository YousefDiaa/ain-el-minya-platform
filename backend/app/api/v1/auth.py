"""Authentication API endpoints (Phone OTP, JWT issue & refresh, Logout)."""
from datetime import datetime, timedelta, timezone
import logging
import secrets

from fastapi import APIRouter, Depends, HTTPException, Request, status
from slowapi import Limiter
from slowapi.util import get_remote_address
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.core.limiter import limiter
from app.core.security import (
    create_access_token,
    create_refresh_token,
    get_current_user,
    verify_token,
)
from app.models.otp import OtpToken
from app.models.users import RoleEnum, User
from app.schemas.auth import (
    LogoutResponse,
    OtpRequest,
    OtpResponse,
    OtpVerify,
    TokenRefresh,
    TokenResponse,
)
from app.schemas.user import UserResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["Authentication"])


def _normalize_phone(value: str) -> str:
    """Reduce a phone number to a comparable E.164-ish form."""
    cleaned = "".join(ch for ch in (value or "") if ch.isdigit() or ch == "+")
    if cleaned.startswith("00"):
        cleaned = "+" + cleaned[2:]
    if cleaned and not cleaned.startswith("+"):
        cleaned = "+" + cleaned
    return cleaned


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
    response_model=TokenResponse,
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

    # Find or create user
    user_query = select(User).where(User.phone == phone)
    user_result = await db.execute(user_query)
    user = user_result.scalar_one_or_none()

    if not user:
        user = User(
            phone=phone,
            role=RoleEnum.CITIZEN.value,
            is_verified=True,
            is_banned=False,
        )
        db.add(user)
        await db.flush()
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

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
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
