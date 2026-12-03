"""Authentication Pydantic schemas."""
from typing import Optional
from pydantic import BaseModel, EmailStr, Field
from app.schemas.user import UserResponse


class OtpRequest(BaseModel):
    """Request payload to initiate phone OTP."""
    phone: str = Field(..., min_length=10, max_length=20, examples=["+201012345678", "01012345678"])


class OtpResponse(BaseModel):
    """Response returned upon OTP dispatch."""
    message_ar: str
    message_en: str
    expires_in_seconds: int


class OtpVerify(BaseModel):
    """Verification payload with phone and 6-digit OTP code."""
    phone: str = Field(..., min_length=10, max_length=20)
    code: str = Field(..., min_length=6, max_length=6, examples=["123456"])


class TokenResponse(BaseModel):
    """Bearer JWT tokens and authenticated user profile."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserResponse


class OtpVerifyResponse(BaseModel):
    """Result of an OTP verification.

    Known accounts get tokens straight away. A phone with no account gets
    `requires_registration` plus a short-lived registration token, so the app
    can collect the citizen's details and finish creating the account.
    """
    requires_registration: bool = False
    registration_token: Optional[str] = None
    access_token: Optional[str] = None
    refresh_token: Optional[str] = None
    token_type: str = "bearer"
    user: Optional[UserResponse] = None


class RegisterRequest(BaseModel):
    """Finish signup for a phone that was just verified by OTP."""
    registration_token: str = Field(..., min_length=10)
    name_ar: str = Field(..., min_length=2, max_length=255)
    email: Optional[EmailStr] = None


class AdminLoginRequest(BaseModel):
    """Email + password sign-in for the admin dashboard."""
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=200)


class TokenRefresh(BaseModel):
    """Payload to refresh an expired access token."""
    refresh_token: str


class LogoutResponse(BaseModel):
    """Response on session termination."""
    message_ar: str
    message_en: str
