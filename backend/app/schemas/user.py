"""User Pydantic schemas."""
from datetime import datetime
from typing import Optional
import uuid
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserBase(BaseModel):
    """Base user fields."""
    phone: str
    email: Optional[EmailStr] = None
    name_ar: Optional[str] = None
    name_en: Optional[str] = None
    avatar_url: Optional[str] = None


class UserCreate(UserBase):
    """Schema for user registration / onboarding."""
    role: Optional[str] = "citizen"


class UserUpdate(BaseModel):
    """Schema for updating user profile."""
    name_ar: Optional[str] = Field(None, max_length=255)
    name_en: Optional[str] = Field(None, max_length=255)
    email: Optional[EmailStr] = None
    avatar_url: Optional[str] = None


class UserAdminUpdate(UserUpdate):
    """Admin updates including role and ban status."""
    role: Optional[str] = None
    is_banned: Optional[bool] = None
    ban_reason: Optional[str] = None
    is_verified: Optional[bool] = None


class UserResponse(BaseModel):
    """Public user response schema."""
    id: uuid.UUID
    phone: str
    email: Optional[str] = None
    name_ar: Optional[str] = None
    name_en: Optional[str] = None
    role: str
    is_verified: bool
    is_banned: bool
    ban_reason: Optional[str] = None
    avatar_url: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
