import {
  AdminKPIResponse,
  ALLOWED_TRANSITIONS,
  CategoryInfo,
  DashboardKPIResponse,
  GeoJsonFeatureCollection,
  HeatmapResponse,
  ReportDetailResponse,
  ReportResponse,
  ReportStatus,
  ReportStatusUpdate,
} from "./types";
import {
  MOCK_ADMIN_KPIS,
  MOCK_DASHBOARD_KPIS,
  MOCK_GEOJSON_FEATURES,
  MOCK_HEATMAP,
  MOCK_REPORTS,
} from "./mock-data";

export { ALLOWED_TRANSITIONS };

// The deployed dashboard talks to the hosted API. Without an explicit
// NEXT_PUBLIC_API_URL at build time, a Vercel build would otherwise fall back to
// localhost and every number on the page would be a placeholder.
const HOSTED_API_URL = "https://ain-el-minya-api.onrender.com/api/v1";

function resolveApiBaseUrl(): string {
  const fromEnv = process.env.NEXT_PUBLIC_API_URL;
  if (fromEnv) return fromEnv;
  if (typeof window !== "undefined") {
    const host = window.location.hostname;
    if (host !== "localhost" && host !== "127.0.0.1") return HOSTED_API_URL;
  }
  return "http://localhost:8000/api/v1";
}

export const API_BASE_URL = resolveApiBaseUrl();

export function getPhotoUrl(url?: string | null): string {
  if (!url) return "";
  if (url.startsWith("http://") || url.startsWith("https://")) {
    return url;
  }
  const baseUrl = API_BASE_URL.replace(/\/api\/v1\/?$/, "");
  return `${baseUrl}${url.startsWith("/") ? "" : "/"}${url}`;
}

export async function fetchWithFallback<T>(
  endpoint: string,
  mockFallback: T,
  init?: RequestInit
): Promise<T> {
  const forceMock = process.env.NEXT_PUBLIC_USE_MOCK === "true";
  if (forceMock) return mockFallback;

  let res: Response;
  try {
    const token =
      typeof window !== "undefined"
        ? localStorage.getItem("access_token")
        : null;

    const headers: Record<string, string> = {
      "Content-Type": "application/json",
      ...(init?.headers as Record<string, string>),
    };
    if (token) {
      headers["Authorization"] = `Bearer ${token}`;
    }

    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 70000);

    res = await fetch(`${API_BASE_URL}${endpoint}`, {
      ...init,
      headers,
      signal: controller.signal,
    });
    clearTimeout(timeout);
  } catch (networkError) {
    console.warn(`[API] Request to ${endpoint} failed (${networkError}). Using fallback data.`);
    return mockFallback;
  }

  if (res.status === 401 && typeof window !== "undefined" && localStorage.getItem("access_token")) {
    localStorage.removeItem("access_token");
    window.dispatchEvent(new Event("auth:unauthorized"));
  }

  // HTTP 4xx client errors represent explicit validation or business rule rejections by the backend,
  // not network failures or server outages. Do NOT return mock fallback; parse error and throw.
  if (res.status >= 400 && res.status < 500 && res.status !== 401) {
    let errorDetail = "";
    try {
      const rawText = await res.text();
      try {
        const errorData = JSON.parse(rawText);
        errorDetail =
          errorData?.detail?.message_en ||
          errorData?.detail?.message_ar ||
          (typeof errorData?.detail === "string" ? errorData.detail : null) ||
          errorData?.message ||
          rawText;
      } catch {
        errorDetail = rawText;
      }
    } catch {
      errorDetail = res.statusText;
    }
    throw new Error(errorDetail || `Request failed with status ${res.status}`);
  }

  // 5xx server errors or other non-2xx responses fall back to mock data
  if (!res.ok) {
    console.warn(`[API] ${endpoint} returned status ${res.status}. Falling back to mock.`);
    return mockFallback;
  }

  try {
    return (await res.json()) as T;
  } catch (parseError) {
    console.warn(`[API] Parsing JSON from ${endpoint} failed (${parseError}). Using fallback data.`);
    return mockFallback;
  }
}

export interface AdminNotification {
  id: string;
  user_id: string;
  report_id?: string | null;
  type: string;
  title_ar?: string | null;
  title_en?: string | null;
  body_ar?: string | null;
  body_en?: string | null;
  is_read: boolean;
  created_at: string;
}

/** In-app notifications for the signed-in staff account. */
export const notificationsApi = {
  list: () => fetchWithFallback<AdminNotification[]>("/notifications", []),
  markRead: (id: string) =>
    fetchWithFallback<{ message: string; id: string }>(
      `/notifications/${id}/read`,
      { message: "", id },
      { method: "PATCH" }
    ),
};

export const civicApi = {
  getDashboardKPIs: () =>
    fetchWithFallback<DashboardKPIResponse>("/admin/dashboard", MOCK_DASHBOARD_KPIS),

  getAdminKPIs: () =>
    fetchWithFallback<AdminKPIResponse>("/admin/kpis", MOCK_ADMIN_KPIS),

  getHeatmap: () =>
    fetchWithFallback<HeatmapResponse>("/admin/heatmap", MOCK_HEATMAP),

  getReports: (params?: {
    status?: string;
    category?: string;
    district?: string;
    priority?: string;
    search?: string;
  }) => {
    let query = "";
    if (params) {
      const q = new URLSearchParams();
      if (params.status && params.status !== "all") q.set("status", params.status);
      if (params.category && params.category !== "all") q.set("category", params.category);
      if (params.district && params.district !== "all") q.set("district", params.district);
      if (params.priority && params.priority !== "all") q.set("priority", params.priority);
      if (params.search) q.set("search", params.search);
      query = `?${q.toString()}`;
    }
    return fetchWithFallback<ReportResponse[]>(`/reports${query}`, MOCK_REPORTS);
  },

  getReportDetail: (id: string) => {
    const fallback = MOCK_REPORTS.find((r) => r.id === id) || MOCK_REPORTS[0];
    const detailFallback: ReportDetailResponse = {
      ...fallback,
      history: [
        {
          id: "hist-1",
          report_id: fallback.id,
          old_status: null,
          new_status: "submitted",
          changed_by: null,
          note: "بلاغ جديد مسجل عبر منصة عين المنيا الذكية",
          created_at: fallback.created_at,
        },
        {
          id: "hist-2",
          report_id: fallback.id,
          old_status: "submitted",
          new_status: fallback.status,
          changed_by: null,
          note: "تم استلام البلاغ وتوجيهه إلى الفريق الميداني المختص بالمركز",
          created_at: fallback.updated_at,
        },
      ],
    };
    return fetchWithFallback<ReportDetailResponse>(`/reports/${id}`, detailFallback);
  },

  updateReportStatus: async (
    id: string,
    payload: ReportStatusUpdate
  ): Promise<ReportResponse> => {
    const existingIndex = MOCK_REPORTS.findIndex((r) => r.id === id || r.report_number === id);
    // The live dashboard has no mock reports, so this lookup usually finds nothing.
    // The PATCH below must never depend on it.
    const existing = existingIndex !== -1 ? MOCK_REPORTS[existingIndex] : undefined;
    const currentStatus = (payload.old_status || existing?.status) as ReportStatus | undefined;
    const newStatus = (payload.status || payload.new_status || currentStatus || "submitted") as ReportStatus;

    // Enforce backend FSM transition rules so offline testing doesn't permit illegal transitions.
    // Only when the current status is known; the backend still validates the transition.
    if (currentStatus && currentStatus !== newStatus) {
      const allowed = ALLOWED_TRANSITIONS[currentStatus] || [];
      if (!allowed.includes(newStatus)) {
        throw new Error(
          `Invalid status transition from '${currentStatus}' to '${newStatus}'`
        );
      }
    }

    const base = (existing ?? {}) as ReportResponse;
    const updatedFallback: ReportResponse = {
      ...base,
      status: newStatus,
      resolution_note: payload.note ?? base.resolution_note ?? null,
      updated_at: new Date().toISOString(),
      resolved_at: newStatus === "resolved" ? new Date().toISOString() : base.resolved_at ?? null,
    };

    if (existingIndex !== -1) {
      MOCK_REPORTS[existingIndex] = updatedFallback;
    }

    return fetchWithFallback<ReportResponse>(`/reports/${id}/status`, updatedFallback, {
      method: "PATCH",
      body: JSON.stringify(payload),
    });
  },

  getPublicMap: () =>
    fetchWithFallback<GeoJsonFeatureCollection>("/reports/map", MOCK_GEOJSON_FEATURES),
};

export const CIVIC_CATEGORIES: Record<string, CategoryInfo> = {
  water: {
    key: "water",
    label_ar: "تسريبات المياه",
    label_en: "Water Leak",
    color: "#0284c7", // Sky 600
    badgeClass: "bg-sky-50 text-sky-700 border-sky-200",
    sla_hours: 24,
    icon: "Droplets",
  },
  garbage: {
    key: "garbage",
    label_ar: "تراكم القمامة",
    label_en: "Garbage Accumulation",
    color: "#ea580c", // Orange 600
    badgeClass: "bg-orange-50 text-orange-700 border-orange-200",
    sla_hours: 48,
    icon: "Trash2",
  },
  road: {
    key: "road",
    label_ar: "تلف الطرق",
    label_en: "Road Damage",
    color: "#475569", // Slate 600
    badgeClass: "bg-slate-100 text-slate-700 border-slate-300",
    sla_hours: 72,
    icon: "Truck",
  },
  lighting: {
    key: "lighting",
    label_ar: "أعطال الإنارة",
    label_en: "Lighting Failure",
    color: "#eab308", // Yellow 500
    badgeClass: "bg-yellow-50 text-yellow-800 border-yellow-200",
    sla_hours: 96,
    icon: "Lightbulb",
  },
  other: {
    key: "other",
    label_ar: "مشكلة أخرى",
    label_en: "Other Issue",
    color: "#8b5cf6", // Violet 500
    badgeClass: "bg-violet-50 text-violet-700 border-violet-200",
    sla_hours: 72,
    icon: "AlertCircle",
  },
};

export const EL_MINYA_DISTRICTS = [
  { key: "مدينة المنيا", label_ar: "مدينة المنيا", label_en: "El Minya City" },
  { key: "المنيا الجديدة", label_ar: "المنيا الجديدة", label_en: "New Minya" },
  { key: "ملوي", label_ar: "ملوي", label_en: "Mallawi" },
  { key: "سمالوط", label_ar: "سمالوط", label_en: "Samalut" },
  { key: "بني مزار", label_ar: "بني مزار", label_en: "Bani Mazar" },
  { key: "مغاغة", label_ar: "مغاغة", label_en: "Maghagha" },
  { key: "أبو قرقاص", label_ar: "أبو قرقاص", label_en: "Abu Qurqas" },
  { key: "مطاي", label_ar: "مطاي", label_en: "Matai" },
  { key: "دير مواس", label_ar: "دير مواس", label_en: "Deir Mowas" },
  { key: "العدوة", label_ar: "العدوة", label_en: "Al Idwah" },
];

export function exportToCsv(
  filename: string,
  rows: Record<string, any>[],
  headers: { key: string; label: string }[]
) {
  const headerLine = headers.map((h) => `"${h.label}"`).join(",");
  const dataLines = rows.map((row) =>
    headers
      .map((h) => {
        const val = row[h.key] ?? "";
        return `"${String(val).replace(/"/g, '""')}"`;
      })
      .join(",")
  );
  // Prepend UTF-8 BOM (\uFEFF) so Excel displays Arabic characters correctly
  const csvContent = "\uFEFF" + [headerLine, ...dataLines].join("\r\n");
  const blob = new Blob([csvContent], { type: "text/csv;charset=utf-8;" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.setAttribute("href", url);
  link.setAttribute("download", `${filename}.csv`);
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
}
