"""User model and roles."""
import enum
import uuid
from sqlalchemy import Boolean, Column, DateTime, String, Text, func
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from app.core.types import UUID
from sqlalchemy.orm import relationship

from app.core.database import Base


class RoleEnum(str, enum.Enum):
    """User role enumeration."""
    CITIZEN = "citizen"
    FIELD_TECH = "field_tech"
    AUTHORITY_OFFICER = "authority_officer"
    SUPERVISOR = "supervisor"
    MODERATOR = "moderator"
    SUPER_ADMIN = "super_admin"


class User(Base):
    """User account entity."""
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    phone = Column(String(20), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=True, index=True)
    name_ar = Column(String(255), nullable=True)
    name_en = Column(String(255), nullable=True)
    role = Column(String(50), nullable=False, default=RoleEnum.CITIZEN.value, index=True)
    is_verified = Column(Boolean, default=False, nullable=False)
    is_banned = Column(Boolean, default=False, nullable=False)
    ban_reason = Column(Text, nullable=True)
    avatar_url = Column(Text, nullable=True)
    # Only set for accounts that sign in with email + password (admin/staff).
    password_hash = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    # Relationships
    reports = relationship("Report", back_populates="citizen", foreign_keys="Report.citizen_id")
    assigned_reports = relationship("Report", back_populates="assigned_user", foreign_keys="Report.assigned_to")
    notifications = relationship("Notification", back_populates="user", cascade="all, delete-orphan")
