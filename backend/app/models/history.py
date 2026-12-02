"""Report status history model."""
import uuid
from sqlalchemy import Column, DateTime, ForeignKey, String, Text, func
from app.core.types import UUID
from sqlalchemy.orm import relationship

from app.core.database import Base


class ReportStatusHistory(Base):
    """Audit log tracking report status transitions."""
    __tablename__ = "report_status_history"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    report_id = Column(UUID(as_uuid=True), ForeignKey("reports.id", ondelete="CASCADE"), nullable=False, index=True)
    old_status = Column(String(50), nullable=True)
    new_status = Column(String(50), nullable=False)
    changed_by = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    note = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    report = relationship("Report", back_populates="history")
    actor = relationship("User", foreign_keys=[changed_by])
