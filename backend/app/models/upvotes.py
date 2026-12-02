"""Report upvotes model."""
from sqlalchemy import Column, DateTime, ForeignKey, func
from app.core.types import UUID
from sqlalchemy.orm import relationship

from app.core.database import Base


class ReportUpvote(Base):
    """Citizen upvotes / confirmations of infrastructure problems."""
    __tablename__ = "report_upvotes"

    report_id = Column(UUID(as_uuid=True), ForeignKey("reports.id", ondelete="CASCADE"), primary_key=True)
    citizen_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    report = relationship("Report", back_populates="upvotes")
    citizen = relationship("User", foreign_keys=[citizen_id])
