"""Notifications model and enums."""
import enum
import uuid
from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Index, String, Text, func
from app.core.types import UUID
from sqlalchemy.orm import relationship

from app.core.database import Base


class NotificationTypeEnum(str, enum.Enum):
    """Notification event types."""
    CONFIRMATION = "confirmation"
    STATUS_UPDATE = "status_update"
    SLA_WARNING = "sla_warning"
    ESCALATION = "escalation"
    RESOLUTION = "resolution"
    REJECTION = "rejection"
    ASSIGNMENT = "assignment"
    SYSTEM = "system"


class Notification(Base):
    """User in-app notifications."""
    __tablename__ = "notifications"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    report_id = Column(UUID(as_uuid=True), ForeignKey("reports.id", ondelete="SET NULL"), nullable=True)
    type = Column(String(50), nullable=False)
    title_ar = Column(Text, nullable=True)
    title_en = Column(Text, nullable=True)
    body_ar = Column(Text, nullable=True)
    body_en = Column(Text, nullable=True)
    is_read = Column(Boolean, default=False, nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    user = relationship("User", back_populates="notifications")
    report = relationship("Report")
