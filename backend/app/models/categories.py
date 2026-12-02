"""Report categories model."""
import uuid
from sqlalchemy import Boolean, Column, Integer, String
from app.core.types import UUID

from app.core.database import Base


class ReportCategory(Base):
    """Configurable civic issue categories."""
    __tablename__ = "report_categories"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    key = Column(String(100), unique=True, nullable=False, index=True)  # garbage, road, lighting, water, other
    label_ar = Column(String(255), nullable=False)
    label_en = Column(String(255), nullable=False)
    icon = Column(String(100), nullable=True)
    sla_hours = Column(Integer, nullable=False, default=72)
    priority = Column(Integer, default=5, nullable=False)  # display order
    is_active = Column(Boolean, default=True, nullable=False)
