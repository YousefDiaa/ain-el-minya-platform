"""Authority Pydantic schemas."""
from datetime import datetime
from typing import Optional
import uuid
from pydantic import BaseModel, ConfigDict, EmailStr


class AuthorityBase(BaseModel):
    """Base fields for an authority."""
    name_ar: str
    name_en: Optional[str] = None
    category: str
    district: Optional[str] = None
    contact_email: Optional[EmailStr] = None
    sla_hours: int = 72


class AuthorityCreate(AuthorityBase):
    """Payload to create an authority."""
    pass


class AuthorityResponse(AuthorityBase):
    """Authority response model."""
    id: uuid.UUID
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
