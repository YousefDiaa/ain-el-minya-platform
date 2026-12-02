"""Analytics snapshot model."""
import uuid
from sqlalchemy import (
    Column,
    Date,
    DateTime,
    Float,
    Integer,
    JSON,
    String,
    UniqueConstraint,
    func,
    UUID,
)

from app.core.database import Base


class AnalyticsSnapshot(Base):
    """Daily aggregated analytical KPIs by district and category."""
    __tablename__ = "analytics_snapshots"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    snapshot_date = Column(Date, nullable=False, index=True)
    district = Column(String(100), nullable=True)
    category = Column(String(100), nullable=True)
    total_reports = Column(Integer, default=0, nullable=False)
    resolved_reports = Column(Integer, default=0, nullable=False)
    escalated_reports = Column(Integer, default=0, nullable=False)
    avg_resolution_hours = Column(Float, nullable=True)
    citizen_satisfaction = Column(Float, nullable=True)
    metrics = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    __table_args__ = (
        UniqueConstraint("snapshot_date", "district", "category", name="uq_snapshot_date_district_category"),
    )
