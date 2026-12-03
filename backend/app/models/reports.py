"""Reports model and enums."""
import enum
import uuid
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    JSON,
    LargeBinary,
    String,
    Text,
    func,
    UUID,
)
from sqlalchemy.orm import relationship
from sqlalchemy.types import TypeDecorator, UserDefinedType
import geoalchemy2

from app.core.database import Base


class CompatiblePoint(TypeDecorator):
    """Spatial point type that degrades gracefully to string on SQLite."""
    impl = UserDefinedType
    cache_ok = True

    def load_dialect_impl(self, dialect):
        if dialect.name == "postgresql":
            return dialect.type_descriptor(geoalchemy2.Geography(geometry_type="POINT", srid=4326))
        return dialect.type_descriptor(String(255))


class ReportStatusEnum(str, enum.Enum):
    """Lifecycle status for civic reports."""
    SUBMITTED = "submitted"
    AI_ANALYZING = "ai_analyzing"
    PENDING_REVIEW = "pending_review"
    ROUTED = "routed"
    IN_PROGRESS = "in_progress"
    ESCALATED = "escalated"
    RESOLVED = "resolved"
    REJECTED = "rejected"
    DUPLICATE = "duplicate"


class PriorityEnum(str, enum.Enum):
    """Report urgency priority level."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class Report(Base):
    """Civic infrastructure issue report."""
    __tablename__ = "reports"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    report_number = Column(String(20), unique=True, nullable=False, index=True)  # e.g. MNY-2026-00001
    citizen_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)

    # Content
    description = Column(Text, nullable=False)
    category = Column(String(100), nullable=True, index=True)  # garbage | road | lighting | water | other

    # Photo & Security
    photo_url = Column(Text, nullable=False)
    photo_thumbnail_url = Column(Text, nullable=True)
    photo_signature = Column(Text, nullable=False)  # HMAC-SHA256 signature
    photo_metadata = Column(JSON, nullable=True)     # {captured_at, app_version, nonce, lat, lng, user_id}
    # Photo bytes are kept in Postgres so report evidence survives container
    # restarts and redeploys (Render's local disk is ephemeral).
    photo_blob = Column(LargeBinary, nullable=True)
    photo_mime = Column(String(64), nullable=True)

    # Location
    location = Column(CompatiblePoint, nullable=True)
    lat = Column(Float, nullable=False)
    lng = Column(Float, nullable=False)
    address = Column(Text, nullable=True)
    district = Column(String(100), nullable=True)

    # AI Analysis
    ai_category = Column(String(100), nullable=True)
    ai_confidence = Column(Float, nullable=True)
    ai_priority = Column(String(20), nullable=True)   # low | medium | high | critical
    ai_tags = Column(JSON, nullable=True)             # list of string tags
    ai_description_ar = Column(Text, nullable=True)
    ai_description_en = Column(Text, nullable=True)
    ai_analysis_raw = Column(JSON, nullable=True)     # raw AI response
    ai_verified = Column(Boolean, default=False, nullable=False)
    needs_human_review = Column(Boolean, default=False, nullable=False)

    # Status & Routing
    status = Column(String(50), nullable=False, default=ReportStatusEnum.SUBMITTED.value, index=True)
    authority_id = Column(UUID(as_uuid=True), ForeignKey("authorities.id", ondelete="SET NULL"), nullable=True, index=True)
    assigned_to = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    duplicate_of = Column(UUID(as_uuid=True), ForeignKey("reports.id", ondelete="SET NULL"), nullable=True)
    rejection_reason = Column(Text, nullable=True)

    # SLA
    sla_deadline = Column(DateTime(timezone=True), nullable=True)
    sla_warning_sent = Column(Boolean, default=False, nullable=False)
    escalated_at = Column(DateTime(timezone=True), nullable=True)
    escalation_level = Column(Integer, default=0, nullable=False)  # 0=none, 1=supervisor, 2=official_complaint

    # Resolution
    resolution_note = Column(Text, nullable=True)
    resolution_photo_url = Column(Text, nullable=True)
    resolved_at = Column(DateTime(timezone=True), nullable=True)
    resolved_by = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    # Meta
    upvote_count = Column(Integer, default=0, nullable=False)
    view_count = Column(Integer, default=0, nullable=False)
    is_public = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False, index=True)
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    # Relationships
    citizen = relationship("User", foreign_keys=[citizen_id], back_populates="reports")
    assigned_user = relationship("User", foreign_keys=[assigned_to], back_populates="assigned_reports")
    authority = relationship("Authority", back_populates="reports")
    history = relationship("ReportStatusHistory", back_populates="report", cascade="all, delete-orphan")
    upvotes = relationship("ReportUpvote", back_populates="report", cascade="all, delete-orphan")
