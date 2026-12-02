import {
  AdminKPIResponse,
  DashboardKPIResponse,
  GeoJsonFeatureCollection,
  HeatmapResponse,
  ReportDetailResponse,
  ReportResponse,
} from "./types";

// Neutral fallback values. These are shown only when the API is unreachable.
// They are empty/zero on purpose: the dashboard must never display invented numbers.

export const MOCK_DASHBOARD_KPIS: DashboardKPIResponse = {
  total_reports: 0,
  resolved_count: 0,
  resolved_percentage: 0,
  pending_count: 0,
  escalated_count: 0,
  avg_resolution_hours: 0,
  ai_accuracy: 0,
};

export const MOCK_ADMIN_KPIS: AdminKPIResponse = {
  category_breakdown: {},
  registered_citizens: 0,
  total_upvotes: 0,
  sla_compliance_rate: 0,
};

export const MOCK_REPORTS: ReportResponse[] = [];

export const MOCK_HEATMAP: HeatmapResponse = { points: [] };

export const MOCK_GEOJSON_FEATURES: GeoJsonFeatureCollection = {
  type: "FeatureCollection",
  features: [],
};

export const MOCK_VOLUME_TREND_30_DAYS: {
  date: string;
  total: number;
  resolved: number;
  escalated: number;
}[] = [];

export const MOCK_CATEGORY_COMPARISON = [
  { category_ar: "تراكم القمامة", category_en: "Garbage", current: 0, previous: 0, key: "garbage" },
  { category_ar: "تسريبات المياه", category_en: "Water Leaks", current: 0, previous: 0, key: "water" },
  { category_ar: "تلف الطرق", category_en: "Road Damage", current: 0, previous: 0, key: "road" },
  { category_ar: "أعطال الإنارة", category_en: "Lighting", current: 0, previous: 0, key: "lighting" },
  { category_ar: "مشاكل أخرى", category_en: "Other Issues", current: 0, previous: 0, key: "other" },
];

export const MOCK_SLA_COMPLIANCE_BY_AUTHORITY: {
  authority_ar: string;
  authority_en: string;
  rate: number;
  target: number;
  category: string;
}[] = [];

export const MOCK_STATUS_DISTRIBUTION = [
  { name_ar: "تم الإنجاز", name_en: "Resolved", value: 0, color: "#10b981" },
  { name_ar: "قيد التنفيذ", name_en: "In Progress", value: 0, color: "#06b6d4" },
  { name_ar: "مصعدة (SLA)", name_en: "Escalated", value: 0, color: "#ef4444" },
  { name_ar: "جديدة وموجهة", name_en: "Submitted/Routed", value: 0, color: "#3b82f6" },
];
