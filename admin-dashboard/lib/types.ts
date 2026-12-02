export type CategoryKey = "water" | "garbage" | "road" | "lighting" | "other";

export type ReportStatus =
  | "submitted"
  | "ai_analyzing"
  | "pending_review"
  | "routed"
  | "in_progress"
  | "escalated"
  | "resolved"
  | "rejected"
  | "duplicate";

export type PriorityLevel = "low" | "medium" | "high" | "critical";

export const ALLOWED_TRANSITIONS: Record<string, ReportStatus[]> = {
  submitted: ["ai_analyzing", "routed", "pending_review", "rejected", "duplicate"],
  ai_analyzing: ["routed", "pending_review", "duplicate", "rejected"],
  pending_review: ["routed", "rejected"],
  routed: ["in_progress", "rejected"],
  in_progress: ["resolved", "escalated", "rejected"],
  escalated: ["in_progress", "resolved", "rejected"],
  duplicate: ["resolved", "rejected"],
  resolved: [],
  rejected: [],
};

export interface DashboardKPIResponse {
  total_reports: number;
  resolved_count: number;
  resolved_percentage: number;
  pending_count: number;
  escalated_count: number;
  avg_resolution_hours: number;
  ai_accuracy: number;
}

export interface AdminKPIResponse {
  category_breakdown: Record<string, number>;
  registered_citizens: number;
  total_upvotes: number;
  sla_compliance_rate: number;
}

export interface HeatmapPoint {
  lat: number;
  lng: number;
  weight: number;
  category: string;
}

export interface HeatmapResponse {
  points: HeatmapPoint[];
}

export interface ReportStatusHistoryItem {
  id: string;
  report_id: string;
  old_status: string | null;
  new_status: string;
  changed_by: string | null;
  note: string | null;
  created_at: string;
}

export interface ReportResponse {
  id: string;
  report_number: string;
  citizen_id?: string | null;
  citizen_name?: string | null;
  description: string;
  category: CategoryKey | string;
  photo_url: string;
  photo_thumbnail_url?: string | null;
  photo_signature?: string | null;
  lat: number;
  lng: number;
  address?: string | null;
  district?: string | null;
  ai_category?: string | null;
  ai_confidence?: number | null;
  ai_priority?: PriorityLevel | null;
  ai_tags?: string[] | null;
  ai_description_ar?: string | null;
  ai_description_en?: string | null;
  ai_verified: boolean;
  needs_human_review: boolean;
  status: ReportStatus;
  authority_id?: string | null;
  assigned_to?: string | null;
  duplicate_of?: string | null;
  rejection_reason?: string | null;
  sla_deadline?: string | null;
  sla_warning_sent: boolean;
  escalated_at?: string | null;
  escalation_level: number;
  resolution_note?: string | null;
  resolution_photo_url?: string | null;
  resolved_at?: string | null;
  upvote_count: number;
  view_count: number;
  is_public: boolean;
  created_at: string;
  updated_at: string;
}

export interface ReportDetailResponse extends ReportResponse {
  history: ReportStatusHistoryItem[];
}

export interface GeoJsonPoint {
  type: "Point";
  coordinates: [number, number]; // [lng, lat]
}

export interface GeoJsonFeatureProperties {
  id: string;
  report_number: string;
  category: string;
  status: ReportStatus;
  priority?: PriorityLevel;
  upvote_count: number;
  district?: string;
  created_at: string;
}

export interface GeoJsonFeature {
  type: "Feature";
  geometry: GeoJsonPoint;
  properties: GeoJsonFeatureProperties;
}

export interface GeoJsonFeatureCollection {
  type: "FeatureCollection";
  features: GeoJsonFeature[];
}

export interface ReportStatusUpdate {
  status?: string;
  new_status?: string;
  old_status?: string;
  note?: string;
  resolution_photo_url?: string;
  rejection_reason?: string;
}

export interface CategoryInfo {
  key: CategoryKey;
  label_ar: string;
  label_en: string;
  color: string;
  badgeClass: string;
  sla_hours: number;
  icon: string;
}
