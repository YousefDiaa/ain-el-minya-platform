"""OTP Token model."""
import uuid
from sqlalchemy import Boolean, Column, DateTime, String, func
from app.core.types import UUID

from app.core.database import Base


class OtpToken(Base):
    """Temporary one-time passwords for mobile authentication."""
    __tablename__ = "otp_tokens"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    phone = Column(String(20), nullable=False, index=True)
    code = Column(String(6), nullable=False)
    purpose = Column(String(50), nullable=False, default="login")  # 'login' | 'register' | 'password_reset'
    expires_at = Column(DateTime(timezone=True), nullable=False)
    used = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
