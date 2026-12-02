"""Government authorities model."""
import uuid
from sqlalchemy import Column, DateTime, Integer, String, func
from app.core.types import UUID
from sqlalchemy.orm import relationship

from app.core.database import Base


class Authority(Base):
    """Responsible government departments and civic authorities."""
    __tablename__ = "authorities"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name_ar = Column(String(255), nullable=False)
    name_en = Column(String(255), nullable=True)
    category = Column(String(100), nullable=False, index=True)  # matches report categories
    district = Column(String(100), nullable=True)
    contact_email = Column(String(255), nullable=True)
    sla_hours = Column(Integer, nullable=False, default=72)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    reports = relationship("Report", back_populates="authority")
