"""Authentication Pydantic schemas."""
from typing import Optional
from pydantic import BaseModel, Field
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


class TokenRefresh(BaseModel):
    """Payload to refresh an expired access token."""
    refresh_token: str


class LogoutResponse(BaseModel):
    """Response on session termination."""
    message_ar: str
    message_en: str
