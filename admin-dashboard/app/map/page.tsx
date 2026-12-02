"use client";

import React, { useEffect, useState, useMemo } from "react";
import { Header } from "@/components/layout/header";
import { IncidentMap } from "@/components/map/incident-map";
import { ReportDetailModal } from "@/components/reports/report-detail-modal";
import { ReportResponse, HeatmapPoint } from "@/lib/types";
import { civicApi, CIVIC_CATEGORIES, EL_MINYA_DISTRICTS } from "@/lib/api";
import { MOCK_HEATMAP, MOCK_REPORTS } from "@/lib/mock-data";
import { useLanguage } from "@/components/providers/LanguageProvider";
import { Flame, MapPin, Filter, Layers } from "lucide-react";

export default function MapPage() {
  const { t, isArabic } = useLanguage();
  const [reports, setReports] = useState<ReportResponse[]>(MOCK_REPORTS);
  const [heatmapPoints, setHeatmapPoints] = useState<HeatmapPoint[]>(
    MOCK_HEATMAP.points
  );
  const [showHeatmap, setShowHeatmap] = useState(false);
  const [selectedCategory, setSelectedCategory] = useState("all");
  const [selectedDistrict, setSelectedDistrict] = useState("all");
  const [selectedReport, setSelectedReport] = useState<ReportResponse | null>(null);

  useEffect(() => {
    async function loadData() {
      try {
        const [repRes, heatRes] = await Promise.all([
          civicApi.getReports(),
          civicApi.getHeatmap(),
        ]);
        setReports(repRes);
        setHeatmapPoints(heatRes.points);
      } catch (err) {
        console.error("Failed to load map data:", err);
      }
    }
    loadData();
    const interval = setInterval(loadData, 5000);
    return () => clearInterval(interval);
  }, []);

  const filteredReports = useMemo(() => {
    return reports.filter((r) => {
      if (selectedCategory !== "all" && r.category !== selectedCategory) return false;
      if (selectedDistrict !== "all" && r.district !== selectedDistrict) return false;
      return true;
    });
  }, [reports, selectedCategory, selectedDistrict]);

  return (
    <div className="space-y-6">
      <Header
        title={t("map.title")}
        subtitle={t("map.subtitle")}
      />

      {/* Control Bar: Filters & Heatmap Toggle */}
      <div className="bg-card border border-border p-4 rounded-xl shadow-xs flex flex-wrap items-center justify-between gap-4">
        <div className="flex flex-wrap items-center gap-3">
          {/* Heatmap Toggle Button */}
          <button
            onClick={() => setShowHeatmap((prev) => !prev)}
            className={`flex items-center gap-2 px-4 py-2 rounded-lg text-xs font-semibold transition-all shadow-xs ${
              showHeatmap
                ? "bg-red-600 text-white hover:bg-red-700 ring-2 ring-red-400"
                : "bg-background border border-border text-foreground hover:bg-muted"
            }`}
          >
            <Flame className={`w-4 h-4 ${showHeatmap ? "text-yellow-300" : "text-red-500"}`} />
            <span>
              {showHeatmap ? t("map.toggle_pins") : t("map.toggle_heatmap")}
            </span>
          </button>

          {/* Category Filter */}
          <select
            value={selectedCategory}
            onChange={(e) => setSelectedCategory(e.target.value)}
            disabled={showHeatmap}
            className="text-xs p-2 rounded-lg border border-border bg-background text-foreground disabled:opacity-50"
          >
            <option value="all">{t("table.all_categories")}</option>
            {Object.values(CIVIC_CATEGORIES).map((c) => (
              <option key={c.key} value={c.key}>
                {isArabic ? c.label_ar : c.label_en}
              </option>
            ))}
          </select>

          {/* District Filter */}
          <select
            value={selectedDistrict}
            onChange={(e) => setSelectedDistrict(e.target.value)}
            disabled={showHeatmap}
            className="text-xs p-2 rounded-lg border border-border bg-background text-foreground disabled:opacity-50"
          >
            <option value="all">{t("table.all_districts")}</option>
            {EL_MINYA_DISTRICTS.map((d) => (
              <option key={d.key} value={d.key}>
                {isArabic ? d.label_ar : d.label_en}
              </option>
            ))}
          </select>
        </div>

        {/* Legend */}
        <div className="flex flex-wrap items-center gap-3 text-[11px] font-medium text-muted-foreground">
          <span className="font-semibold text-foreground">
            {t("map.total_points")}: {showHeatmap ? heatmapPoints.length : filteredReports.length}
          </span>
          <div className="flex items-center gap-2 ps-3 border-s border-border">
            {Object.values(CIVIC_CATEGORIES).map((c) => (
              <div key={c.key} className="flex items-center gap-1">
                <span
                  className="w-2.5 h-2.5 rounded-full"
                  style={{ backgroundColor: c.color }}
                />
                <span>{isArabic ? c.label_ar : c.label_en}</span>
              </div>
            ))}
            <div className="flex items-center gap-1 ms-1">
              <span className="w-2.5 h-2.5 rounded-full bg-red-600 animate-ping" />
              <span className="text-red-600 font-bold">{isArabic ? "مصعّد" : "Escalated"}</span>
            </div>
          </div>
        </div>
      </div>

      {/* Map Container */}
      <div className="h-[650px] w-full rounded-2xl overflow-hidden border border-border shadow-md">
        <IncidentMap
          reports={filteredReports}
          heatmapPoints={heatmapPoints}
          showHeatmap={showHeatmap}
          onSelectReport={(rep) => setSelectedReport(rep)}
          isArabic={isArabic}
        />
      </div>

      {/* Detail Modal when a marker popup is clicked */}
      {selectedReport && (
        <ReportDetailModal
          report={selectedReport}
          onClose={() => setSelectedReport(null)}
          onReportUpdated={(updated) => {
            setReports((prev) =>
              prev.map((r) => (r.id === updated.id ? updated : r))
            );
            setSelectedReport(updated);
          }}
        />
      )}
    </div>
  );
}
