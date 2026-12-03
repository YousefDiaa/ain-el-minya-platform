"use client";

import React, { useState, useMemo, useEffect } from "react";
import {
  Search,
  Filter,
  Download,
  Eye,
  CheckCircle2,
  Clock,
  AlertTriangle,
  ChevronRight,
  ChevronLeft,
  CheckSquare,
  Square,
  ImageOff,
} from "lucide-react";
import { ReportResponse, ReportStatus } from "@/lib/types";
import {
  civicApi,
  CIVIC_CATEGORIES,
  EL_MINYA_DISTRICTS,
  exportToCsv,
  getPhotoUrl,
} from "@/lib/api";
import { useLanguage } from "@/components/providers/LanguageProvider";
import { ReportDetailModal } from "./report-detail-modal";

interface ReportsTableProps {
  initialReports: ReportResponse[];
}

export function ReportsTable({ initialReports }: ReportsTableProps) {
  const { t, isArabic } = useLanguage();
  const [reports, setReports] = useState<ReportResponse[]>(initialReports);

  useEffect(() => {
    setReports(initialReports);
  }, [initialReports]);
  const [search, setSearch] = useState("");
  const [selectedCategory, setSelectedCategory] = useState("all");
  const [selectedStatus, setSelectedStatus] = useState("all");
  const [selectedDistrict, setSelectedDistrict] = useState("all");
  const [selectedPriority, setSelectedPriority] = useState("all");
  const [selectedIds, setSelectedIds] = useState<string[]>([]);
  const [activeModalReport, setActiveModalReport] = useState<ReportResponse | null>(null);

  // Pagination
  const [currentPage, setCurrentPage] = useState(1);
  const pageSize = 10;

  // Filtered reports
  const filteredReports = useMemo(() => {
    return reports.filter((r) => {
      if (selectedCategory !== "all" && r.category !== selectedCategory) return false;
      if (selectedStatus !== "all" && r.status !== selectedStatus) return false;
      if (selectedDistrict !== "all" && r.district !== selectedDistrict) return false;
      if (selectedPriority !== "all" && r.ai_priority !== selectedPriority) return false;
      if (search) {
        const query = search.toLowerCase();
        const matchNum = r.report_number.toLowerCase().includes(query);
        const matchDesc = r.description.toLowerCase().includes(query);
        const matchDist = (r.district || "").toLowerCase().includes(query);
        const matchCitizen = (r.citizen_name || "").toLowerCase().includes(query);
        if (!matchNum && !matchDesc && !matchDist && !matchCitizen) return false;
      }
      return true;
    });
  }, [reports, search, selectedCategory, selectedStatus, selectedDistrict, selectedPriority]);

  const totalPages = Math.ceil(filteredReports.length / pageSize) || 1;
  const paginatedReports = useMemo(() => {
    const start = (currentPage - 1) * pageSize;
    return filteredReports.slice(start, start + pageSize);
  }, [filteredReports, currentPage, pageSize]);

  // Bulk Selection
  const allSelected =
    paginatedReports.length > 0 &&
    paginatedReports.every((r) => selectedIds.includes(r.id));

  const toggleSelectAll = () => {
    if (allSelected) {
      setSelectedIds([]);
    } else {
      setSelectedIds(paginatedReports.map((r) => r.id));
    }
  };

  const toggleSelectRow = (id: string) => {
    setSelectedIds((prev) =>
      prev.includes(id) ? prev.filter((item) => item !== id) : [...prev, id]
    );
  };

  // Bulk actions
  const handleBulkStatusUpdate = async (status: ReportStatus) => {
    if (selectedIds.length === 0) return;
    const updatedList = reports.map((r) => {
      if (selectedIds.includes(r.id)) {
        return { ...r, status, updated_at: new Date().toISOString() };
      }
      return r;
    });
    setReports(updatedList);
    setSelectedIds([]);
  };

  // CSV Export with UTF-8 BOM
  const handleExportCsv = () => {
    const dataToExport =
      selectedIds.length > 0
        ? reports.filter((r) => selectedIds.includes(r.id))
        : filteredReports;

    const headers = [
      { key: "report_number", label: isArabic ? "رقم البلاغ" : "Report #" },
      { key: "created_at", label: isArabic ? "التاريخ" : "Date" },
      { key: "category", label: isArabic ? "التصنيف" : "Category" },
      { key: "priority", label: isArabic ? "الأولوية" : "Priority" },
      { key: "status", label: isArabic ? "الحالة" : "Status" },
      { key: "district", label: isArabic ? "المركز / الحي" : "District" },
      { key: "description", label: isArabic ? "الوصف" : "Description" },
      { key: "upvote_count", label: isArabic ? "أصوات المواطنين" : "Votes" },
    ];

    const rows = dataToExport.map((r) => ({
      report_number: r.report_number,
      created_at: new Date(r.created_at).toLocaleDateString("ar-EG"),
      category: CIVIC_CATEGORIES[r.category]?.label_ar || r.category,
      priority: r.ai_priority || "medium",
      status: r.status,
      district: r.district || "المنيا",
      description: r.description,
      upvote_count: r.upvote_count,
    }));

    exportToCsv("ain_el_minya_reports", rows, headers);
  };

  const handleReportUpdated = (updated: ReportResponse) => {
    setReports((prev) =>
      prev.map((r) => (r.id === updated.id ? updated : r))
    );
  };

  return (
    <div className="space-y-4">
      {/* Search and Filters Bar */}
      <div className="ios-card p-4 space-y-3">
        <div className="flex flex-col md:flex-row gap-3 items-center justify-between">
          {/* Search Box */}
          <div className="relative w-full md:w-96">
            <Search className="w-4 h-4 text-muted-foreground absolute start-3 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              value={search}
              onChange={(e) => {
                setSearch(e.target.value);
                setCurrentPage(1);
              }}
              placeholder={t("table.search")}
              className="w-full text-xs ps-9 pe-4 py-2.5 rounded-lg border border-border bg-background focus:ring-2 focus:ring-primary focus:outline-hidden"
            />
          </div>

          {/* Export CSV Button */}
          <div className="flex items-center gap-2 w-full md:w-auto justify-end">
            <button
              onClick={handleExportCsv}
              className="flex items-center gap-2 px-3.5 py-2 rounded-lg border border-border bg-background hover:bg-muted text-xs font-semibold text-foreground transition-colors shadow-xs"
            >
              <Download className="w-4 h-4 text-primary" />
              <span>{t("table.export_csv")}</span>
            </button>
          </div>
        </div>

        {/* Filter Dropdowns */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5 pt-2 border-t border-border/60">
          {/* Category Filter */}
          <select
            value={selectedCategory}
            onChange={(e) => {
              setSelectedCategory(e.target.value);
              setCurrentPage(1);
            }}
            className="text-xs p-2 rounded-lg border border-border bg-background text-foreground"
          >
            <option value="all">{t("table.all_categories")}</option>
            {Object.values(CIVIC_CATEGORIES).map((c) => (
              <option key={c.key} value={c.key}>
                {isArabic ? c.label_ar : c.label_en}
              </option>
            ))}
          </select>

          {/* Status Filter */}
          <select
            value={selectedStatus}
            onChange={(e) => {
              setSelectedStatus(e.target.value);
              setCurrentPage(1);
            }}
            className="text-xs p-2 rounded-lg border border-border bg-background text-foreground"
          >
            <option value="all">{t("table.all_statuses")}</option>
            <option value="submitted">{t("status.submitted")}</option>
            <option value="in_progress">{t("status.in_progress")}</option>
            <option value="escalated">{t("status.escalated")}</option>
            <option value="resolved">{t("status.resolved")}</option>
            <option value="rejected">{t("status.rejected")}</option>
          </select>

          {/* District Filter */}
          <select
            value={selectedDistrict}
            onChange={(e) => {
              setSelectedDistrict(e.target.value);
              setCurrentPage(1);
            }}
            className="text-xs p-2 rounded-lg border border-border bg-background text-foreground"
          >
            <option value="all">{t("table.all_districts")}</option>
            {EL_MINYA_DISTRICTS.map((d) => (
              <option key={d.key} value={d.key}>
                {isArabic ? d.label_ar : d.label_en}
              </option>
            ))}
          </select>

          {/* Priority Filter */}
          <select
            value={selectedPriority}
            onChange={(e) => {
              setSelectedPriority(e.target.value);
              setCurrentPage(1);
            }}
            className="text-xs p-2 rounded-lg border border-border bg-background text-foreground"
          >
            <option value="all">{t("table.all_priorities")}</option>
            <option value="critical">{t("priority.critical")}</option>
            <option value="high">{t("priority.high")}</option>
            <option value="medium">{t("priority.medium")}</option>
            <option value="low">{t("priority.low")}</option>
          </select>
        </div>
      </div>

      {/* Bulk Action Toolbar if rows are selected */}
      {selectedIds.length > 0 && (
        <div className="bg-primary/10 border border-primary/30 p-3 rounded-xl flex items-center justify-between text-xs animate-in fade-in">
          <div className="flex items-center gap-2 font-medium text-primary">
            <span>
              {selectedIds.length} {t("table.selected")}
            </span>
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={() => handleBulkStatusUpdate("resolved")}
              className="px-3 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white font-semibold transition-colors shadow-xs"
            >
              {t("table.bulk_resolve")}
            </button>
            <button
              onClick={() => handleBulkStatusUpdate("in_progress")}
              className="px-3 py-1.5 rounded-lg bg-cyan-600 hover:bg-cyan-700 text-white font-semibold transition-colors shadow-xs"
            >
              {t("table.bulk_in_progress")}
            </button>
            <button
              onClick={handleExportCsv}
              className="px-3 py-1.5 rounded-lg border border-border bg-card hover:bg-muted text-foreground transition-colors"
            >
              {t("table.export_csv")}
            </button>
          </div>
        </div>
      )}

      {/* Reports Data Table */}
      <div className="ios-card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-xs text-start border-collapse">
            <thead>
              <tr className="bg-muted/40 border-b border-border text-muted-foreground font-semibold">
                <th className="p-3 w-10 text-center">
                  <input
                    type="checkbox"
                    checked={allSelected}
                    onChange={toggleSelectAll}
                    className="rounded border-border"
                  />
                </th>
                <th className="p-3 text-start">{t("table.report_number")}</th>
                <th className="p-3 text-start">{t("table.date")}</th>
                <th className="hidden md:table-cell p-3 text-start">{t("table.category")}</th>
                <th className="hidden md:table-cell p-3 text-start">{t("table.priority")}</th>
                <th className="p-3 text-start">{t("table.status")}</th>
                <th className="hidden md:table-cell p-3 text-start">{t("table.district")}</th>
                <th className="p-3 text-center">{t("table.actions")}</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border">
              {paginatedReports.length === 0 ? (
                <tr>
                  <td colSpan={8} className="p-8 text-center text-muted-foreground">
                    {t("table.no_results")}
                  </td>
                </tr>
              ) : (
                paginatedReports.map((report) => {
                  const isChecked = selectedIds.includes(report.id);
                  const cat =
                    CIVIC_CATEGORIES[report.category] || CIVIC_CATEGORIES.other;

                  let priorityBadge = (
                    <span className="px-2 py-0.5 rounded-md text-[10px] font-semibold bg-emerald-50 text-emerald-700 border border-emerald-200">
                      {isArabic ? "منخفض" : "Low"}
                    </span>
                  );
                  if (report.ai_priority === "critical") {
                    priorityBadge = (
                      <span className="px-2 py-0.5 rounded-md text-[10px] font-semibold bg-red-50 text-red-700 border border-red-200 animate-pulse">
                        {isArabic ? "حرج جداً" : "Critical"}
                      </span>
                    );
                  } else if (report.ai_priority === "high") {
                    priorityBadge = (
                      <span className="px-2 py-0.5 rounded-md text-[10px] font-semibold bg-orange-50 text-orange-700 border border-orange-200">
                        {isArabic ? "عالي" : "High"}
                      </span>
                    );
                  } else if (report.ai_priority === "medium") {
                    priorityBadge = (
                      <span className="px-2 py-0.5 rounded-md text-[10px] font-semibold bg-amber-50 text-amber-700 border border-amber-200">
                        {isArabic ? "متوسط" : "Medium"}
                      </span>
                    );
                  }

                  const STATUS_STYLES: Record<string, string> = {
                    submitted: "bg-[#0A84FF]/10 text-[#0A84FF]",
                    ai_analyzing: "bg-[#BF5AF2]/10 text-[#BF5AF2]",
                    pending_review: "bg-[#FF9F0A]/10 text-[#FF9F0A]",
                    routed: "bg-[#FF6482]/10 text-[#FF6482]",
                    in_progress: "bg-[#64D2FF]/10 text-[#0b7a9e]",
                    escalated: "bg-[#FF453A]/10 text-[#FF453A]",
                    resolved: "bg-[#30D158]/10 text-[#1d8a3e]",
                    rejected: "bg-[#8E8E93]/10 text-[#636366]",
                    duplicate: "bg-[#5E5CE6]/10 text-[#5E5CE6]",
                  };
                  const statusKey = String(report.status || "submitted");
                  const statusLabel = t(`status.${statusKey}` as Parameters<typeof t>[0]);
                  const statusBadge = (
                    <span
                      className={`px-2.5 py-1 rounded-full text-[10px] font-bold whitespace-nowrap ${
                        STATUS_STYLES[statusKey] ?? "bg-secondary text-foreground/70"
                      }`}
                    >
                      {statusLabel === `status.${statusKey}` ? statusKey : statusLabel}
                    </span>
                  );

                  return (
                    <tr
                      key={report.id}
                      className={`hover:bg-muted/30 transition-colors ${
                        isChecked ? "bg-primary/5" : ""
                      }`}
                    >
                      <td className="p-3 text-center">
                        <input
                          type="checkbox"
                          checked={isChecked}
                          onChange={() => toggleSelectRow(report.id)}
                          className="rounded border-border"
                        />
                      </td>
                      <td className="p-3 font-bold text-foreground">
                        <div className="flex items-center gap-2">
                          <ReportThumbnail
                            url={report.photo_url}
                            alt={report.report_number}
                          />
                          <span className="whitespace-nowrap">{report.report_number}</span>
                        </div>
                      </td>
                      <td className="p-3 text-muted-foreground whitespace-nowrap text-xs">
                        <div>
                          {new Date(report.created_at).toLocaleDateString(
                            isArabic ? "ar-EG" : "en-US",
                            { year: "numeric", month: "short", day: "numeric" }
                          )}
                        </div>
                        <div className="text-[11px] text-muted-foreground/80 font-mono">
                          {new Date(report.created_at).toLocaleTimeString(
                            isArabic ? "ar-EG" : "en-US",
                            { hour: "2-digit", minute: "2-digit" }
                          )}
                        </div>
                      </td>
                      <td className="hidden md:table-cell p-3">
                        <span
                          className={`px-2 py-0.5 rounded-md text-[10px] font-semibold border ${cat.badgeClass}`}
                        >
                          {isArabic ? cat.label_ar : cat.label_en}
                        </span>
                      </td>
                      <td className="hidden md:table-cell p-3">{priorityBadge}</td>
                      <td className="p-3">{statusBadge}</td>
                      <td className="hidden md:table-cell p-3 text-foreground whitespace-nowrap">
                        {report.district || "المنيا"}
                      </td>
                      <td className="p-3 text-center">
                        <button
                          onClick={() => setActiveModalReport(report)}
                          className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md border border-border bg-background hover:bg-muted text-primary font-semibold transition-colors"
                        >
                          <Eye className="w-3.5 h-3.5" />
                          <span>{t("table.view")}</span>
                        </button>
                      </td>
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>

        {/* Pagination Controls */}
        <div className="p-4 border-t border-border flex items-center justify-between text-xs text-muted-foreground bg-muted/20">
          <span>
            {t("table.page")} {currentPage} {t("table.of")} {totalPages} ({filteredReports.length} {isArabic ? "بلاغ" : "reports"})
          </span>
          <div className="flex items-center gap-2">
            <button
              onClick={() => setCurrentPage((p) => Math.max(1, p - 1))}
              disabled={currentPage <= 1}
              className="p-1.5 rounded-md border border-border bg-card hover:bg-muted disabled:opacity-40 transition-opacity"
            >
              {isArabic ? <ChevronRight className="w-4 h-4" /> : <ChevronLeft className="w-4 h-4" />}
            </button>
            <button
              onClick={() => setCurrentPage((p) => Math.min(totalPages, p + 1))}
              disabled={currentPage >= totalPages}
              className="p-1.5 rounded-md border border-border bg-card hover:bg-muted disabled:opacity-40 transition-opacity"
            >
              {isArabic ? <ChevronLeft className="w-4 h-4" /> : <ChevronRight className="w-4 h-4" />}
            </button>
          </div>
        </div>
      </div>

      {/* Report Detail Modal */}
      {activeModalReport && (
        <ReportDetailModal
          report={activeModalReport}
          onClose={() => setActiveModalReport(null)}
          onReportUpdated={handleReportUpdated}
        />
      )}
    </div>
  );
}


/** Small evidence thumbnail; falls back to a neutral tile when there is no photo. */
function ReportThumbnail({ url, alt }: { url?: string | null; alt: string }) {
  const src = getPhotoUrl(url);
  const [failed, setFailed] = useState(false);

  if (!src || failed) {
    return (
      <span
        className="w-9 h-9 rounded-lg bg-muted flex items-center justify-center shrink-0"
        title={alt}
      >
        <ImageOff className="w-4 h-4 text-muted-foreground" />
      </span>
    );
  }
  return (
    // eslint-disable-next-line @next/next/no-img-element
    <img
      src={src}
      alt={alt}
      loading="lazy"
      onError={() => setFailed(true)}
      className="w-9 h-9 rounded-lg object-cover border border-border shrink-0 bg-muted"
    />
  );
}
