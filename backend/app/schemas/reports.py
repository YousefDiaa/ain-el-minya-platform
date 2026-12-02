"""Report Pydantic schemas."""
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
import uuid
from pydantic import BaseModel, ConfigDict, Field, field_serializer


class ReportBase(BaseModel):
    """Base fields for reports."""
    description: str = Field(..., min_length=20)
    category: str
    lat: float
    lng: float
    address: Optional[str] = None
    district: Optional[str] = None


class ReportCreate(ReportBase):
    """Schema for internal creation."""
    photo_url: str
    photo_thumbnail_url: Optional[str] = None
    photo_signature: str
    photo_metadata: Optional[Dict[str, Any]] = None


class ReportStatusUpdate(BaseModel):
    """Schema for updating a report status."""
    status: Optional[str] = None
    new_status: Optional[str] = None
    note: Optional[str] = None
    resolution_photo_url: Optional[str] = None
    rejection_reason: Optional[str] = None

    @property
    def target_status(self) -> Optional[str]:
        return self.new_status or self.status


# Alias for compatibility
StatusUpdateRequest = ReportStatusUpdate


class ReportStatusHistoryItem(BaseModel):
    """Audit log item representing a status change."""
    id: uuid.UUID
    report_id: uuid.UUID
    old_status: Optional[str] = None
    new_status: str
    changed_by: Optional[uuid.UUID] = None
    note: Optional[str] = None
    created_at: datetime

    @field_serializer("created_at")
    def serialize_history_created_at(self, dt: datetime, _info) -> str:
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.isoformat()

    model_config = ConfigDict(from_attributes=True)


class ReportResponse(BaseModel):
    """Report response representation."""
    id: uuid.UUID
    report_number: str
    citizen_id: Optional[uuid.UUID] = None
    citizen_name: Optional[str] = None
    description: str
    category: Optional[str] = None
    photo_url: str
    photo_thumbnail_url: Optional[str] = None
    photo_signature: Optional[str] = None
    photo_metadata: Optional[Dict[str, Any]] = None
    lat: float
    lng: float
    address: Optional[str] = None
    district: Optional[str] = None
    ai_category: Optional[str] = None
    ai_confidence: Optional[float] = None
    ai_priority: Optional[str] = None
    ai_tags: Optional[List[str]] = None
    ai_description_ar: Optional[str] = None
    ai_description_en: Optional[str] = None
    ai_verified: bool = False
    needs_human_review: bool = False
    status: str
    authority_id: Optional[uuid.UUID] = None
    assigned_to: Optional[uuid.UUID] = None
    duplicate_of: Optional[uuid.UUID] = None
    rejection_reason: Optional[str] = None
    sla_deadline: Optional[datetime] = None
    sla_warning_sent: bool = False
    escalated_at: Optional[datetime] = None
    escalation_level: int = 0
    resolution_note: Optional[str] = None
    resolution_photo_url: Optional[str] = None
    resolved_at: Optional[datetime] = None
    resolved_by: Optional[uuid.UUID] = None
    upvote_count: int = 0
    view_count: int = 0
    is_public: bool = True
    created_at: datetime
    updated_at: datetime

    @field_serializer("created_at", "updated_at", "sla_deadline", "resolved_at", "escalated_at", check_fields=False)
    def serialize_datetime_fields(self, dt: Optional[datetime], _info) -> Optional[str]:
        if dt is None:
            return None
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.isoformat()

    model_config = ConfigDict(from_attributes=True)


class ReportDetailResponse(ReportResponse):
    """Detailed report response including status history."""
    history: List[ReportStatusHistoryItem] = []


class ReportUpvoteResponse(BaseModel):
    """Response model for citizen upvoting."""
    message: str
    report_id: str
    upvote_count: int


# RFC 7946 GeoJSON Schemas for Public Map (Strictly NO PII)
class GeoJsonPoint(BaseModel):
    type: str = "Point"
    coordinates: List[float]  # [lng, lat]


class GeoJsonFeatureProperties(BaseModel):
    id: str
    report_number: str
    category: Optional[str] = None
    status: str
    priority: Optional[str] = None
    upvote_count: int = 0
    district: Optional[str] = None
    created_at: str


class GeoJsonFeature(BaseModel):
    type: str = "Feature"
    geometry: GeoJsonPoint
    properties: GeoJsonFeatureProperties


class GeoJsonFeatureCollection(BaseModel):
    type: str = "FeatureCollection"
    features: List[GeoJsonFeature]
