"""Admin & Analytics Pydantic schemas."""
from datetime import date, datetime
from typing import Any, Dict, List, Optional
import uuid
from pydantic import BaseModel, ConfigDict, Field


class DashboardKPIResponse(BaseModel):
    """Top-level summary cards for dashboard overview."""
    total_reports: int
    resolved_count: int
    resolved_percentage: float
    pending_count: int
    escalated_count: int
    avg_resolution_hours: float
    ai_accuracy: float = 92.5


# Alias for compatibility
DashboardOverviewResponse = DashboardKPIResponse


class AdminKPIResponse(BaseModel):
    """Detailed analytics KPI breakdown."""
    category_breakdown: Dict[str, int]
    registered_citizens: int
    total_upvotes: int
    sla_compliance_rate: float = 88.0


# Alias for compatibility
KpiAnalyticsResponse = AdminKPIResponse


class HeatmapPoint(BaseModel):
    """Incident coordinate with density weight."""
    lat: float
    lng: float
    weight: float
    category: str


class HeatmapResponse(BaseModel):
    """Heatmap layer coordinates list."""
    points: List[HeatmapPoint]


class SLACheckResponse(BaseModel):
    """Result of SLA check execution."""
    status: str = "success"
    warnings_sent: int
    escalations_level1: int
    escalations_level2: int


# Alias for compatibility
SlaCheckResultResponse = SLACheckResponse


class AnalyticsSnapshotItem(BaseModel):
    """Snapshot detail record."""
    id: uuid.UUID
    snapshot_date: date
    district: Optional[str] = None
    category: Optional[str] = None
    total_reports: int
    resolved_reports: int
    escalated_reports: int
    avg_resolution_hours: Optional[float] = None
    citizen_satisfaction: Optional[float] = None
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


# Alias for compatibility
AnalyticsSnapshotResponse = AnalyticsSnapshotItem


class SnapshotAggregationResponse(BaseModel):
    """Result of daily snapshot aggregation trigger."""
    status: str
    snapshots_created: int
    snapshots: List[Dict[str, Any]]


# Alias for compatibility
RunAnalyticsSnapshotResultResponse = SnapshotAggregationResponse


class TimeTravelRequest(BaseModel):
    """Payload for time travel simulation."""
    report_id: str
    hours_ago: float
