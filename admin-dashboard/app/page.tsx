"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { Header } from "@/components/layout/header";
import { KpiCards } from "@/components/kpi/kpi-cards";
import { IncidentMap } from "@/components/map/incident-map";
import { VolumeTrendChart } from "@/components/charts/volume-trend-chart";
import { CategoryBarChart } from "@/components/charts/category-bar-chart";
import { ReportsTable } from "@/components/reports/reports-table";
import {
  DashboardKPIResponse,
  ReportResponse,
  HeatmapPoint,
} from "@/lib/types";
import { civicApi } from "@/lib/api";
import {
  MOCK_DASHBOARD_KPIS,
  MOCK_HEATMAP,
  MOCK_REPORTS,
} from "@/lib/mock-data";
import { useLanguage } from "@/components/providers/LanguageProvider";
import { MapPin, ArrowUpRight, BarChart2 } from "lucide-react";

export default function OverviewPage() {
  const { t, isArabic } = useLanguage();
  const [kpis, setKpis] = useState<DashboardKPIResponse>(MOCK_DASHBOARD_KPIS);
  const [reports, setReports] = useState<ReportResponse[]>(MOCK_REPORTS);
  const [heatmap, setHeatmap] = useState<HeatmapPoint[]>(MOCK_HEATMAP.points);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function loadData() {
      try {
        const [kpiRes, repRes, heatRes] = await Promise.all([
          civicApi.getDashboardKPIs(),
          civicApi.getReports(),
          civicApi.getHeatmap(),
        ]);
        setKpis(kpiRes);
        setReports(repRes);
        setHeatmap(heatRes.points);
      } catch (err) {
        console.error("Error loading dashboard data:", err);
      } finally {
        setLoading(false);
      }
    }
    loadData();
    const interval = setInterval(loadData, 5000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="space-y-6">
      <Header
        title={isArabic ? "لوحة مؤشرات العمليات البلدية" : "Municipal Operations Overview"}
        subtitle={
          isArabic
            ? "نظرة شاملة فورية على بلاغات المراكز والمدن التسعة بمحافظة المنيا"
            : "Real-time overview of civic reports across 9 El Minya districts"
        }
      />

      {/* 6 KPI Cards */}
      <KpiCards kpis={kpis} isArabic={isArabic} />

      {/* Charts & Interactive Map Preview Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* 30-Day Volume Trend */}
        <div className="lg:col-span-2 bg-card border border-border p-5 rounded-2xl shadow-xs space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="font-bold text-sm text-foreground">
                {isArabic
                  ? "حجم البلاغات اليومية ومعدل الإنجاز"
                  : "Daily Incoming vs Resolved Trend"}
              </h3>
              <p className="text-xs text-muted-foreground">
                {isArabic ? "مؤشر الأداء خلال آخر 30 يوماً" : "Last 30 days performance"}
              </p>
            </div>
            <Link
              href="/analytics"
              className="text-xs text-primary font-semibold flex items-center gap-1 hover:underline"
            >
              <span>{isArabic ? "عرض كل التحليلات" : "Full Analytics"}</span>
              <ArrowUpRight className="w-3.5 h-3.5" />
            </Link>
          </div>
          <VolumeTrendChart isArabic={isArabic} />
        </div>

        {/* Map Preview */}
        <div className="bg-card border border-border p-5 rounded-2xl shadow-xs flex flex-col justify-between space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="font-bold text-sm text-foreground flex items-center gap-2">
                <MapPin className="w-4 h-4 text-primary" />
                <span>{isArabic ? "خريطة البلاغات الحية" : "Live Map Preview"}</span>
              </h3>
              <p className="text-xs text-muted-foreground">
                {isArabic ? "توزيع البلاغات النشطة بالمنيا" : "Active incidents location"}
              </p>
            </div>
            <Link
              href="/map"
              className="text-xs text-primary font-semibold flex items-center gap-1 hover:underline"
            >
              <span>{isArabic ? "الخريطة الكاملة" : "Full Map"}</span>
              <ArrowUpRight className="w-3.5 h-3.5" />
            </Link>
          </div>

          <div className="h-[280px] w-full rounded-xl overflow-hidden border border-border">
            <IncidentMap
              reports={reports}
              heatmapPoints={heatmap}
              showHeatmap={false}
              isArabic={isArabic}
            />
          </div>
        </div>
      </div>

      {/* Category Breakdown & Recent Reports */}
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="font-bold text-base text-foreground">
              {isArabic ? "أحدث البلاغات المسجلة" : "Recent Incident Reports"}
            </h3>
            <p className="text-xs text-muted-foreground">
              {isArabic
                ? "إدارة ومتابعة البلاغات الواردة من المواطنين عبر المنظومة"
                : "Manage and monitor reports submitted by citizens"}
            </p>
          </div>
          <Link
            href="/reports"
            className="text-xs font-semibold text-primary hover:underline flex items-center gap-1"
          >
            <span>{isArabic ? "عرض جدول البلاغات الكامل" : "View All Reports"}</span>
            <ArrowUpRight className="w-3.5 h-3.5" />
          </Link>
        </div>

        <ReportsTable initialReports={reports} />
      </div>
    </div>
  );
}
