"""Category Pydantic schemas."""
from typing import Optional
import uuid
from pydantic import BaseModel, ConfigDict


class CategoryBase(BaseModel):
    """Base fields for a civic issue category."""
    key: str
    label_ar: str
    label_en: str
    icon: Optional[str] = None
    sla_hours: int = 72
    priority: int = 5
    is_active: bool = True


class CategoryCreate(CategoryBase):
    """Payload to create a new category."""
    pass


class CategoryResponse(CategoryBase):
    """Public category response."""
    id: uuid.UUID

    model_config = ConfigDict(from_attributes=True)
