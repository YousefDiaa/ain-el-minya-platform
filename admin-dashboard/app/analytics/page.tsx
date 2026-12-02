"use client";

import React, { useEffect, useState } from "react";
import { Header } from "@/components/layout/header";
import { CategoryBarChart } from "@/components/charts/category-bar-chart";
import { VolumeTrendChart } from "@/components/charts/volume-trend-chart";
import { SlaComplianceChart } from "@/components/charts/sla-compliance-chart";
import { StatusPieChart } from "@/components/charts/status-pie-chart";
import { AdminKPIResponse } from "@/lib/types";
import { civicApi } from "@/lib/api";
import { MOCK_ADMIN_KPIS } from "@/lib/mock-data";
import { useLanguage } from "@/components/providers/LanguageProvider";
import {
  BarChart3,
  TrendingUp,
  ShieldCheck,
  CheckCircle,
  Users,
  ThumbsUp,
  Award,
} from "lucide-react";

export default function AnalyticsPage() {
  const { t, isArabic } = useLanguage();
  const [adminKpis, setAdminKpis] = useState<AdminKPIResponse>(MOCK_ADMIN_KPIS);

  useEffect(() => {
    async function loadKpis() {
      try {
        const data = await civicApi.getAdminKPIs();
        setAdminKpis(data);
      } catch (err) {
        console.error("Failed to load admin KPIs:", err);
      }
    }
    loadKpis();
  }, []);

  return (
    <div className="space-y-6">
      <Header
        title={t("analytics.title")}
        subtitle={t("analytics.subtitle")}
      />

      {/* Top Highlights Banner */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="bg-card border border-border p-4 rounded-xl shadow-xs flex items-center gap-4">
          <div className="p-3 rounded-lg bg-emerald-50 text-emerald-600 border border-emerald-200">
            <Award className="w-5 h-5" />
          </div>
          <div>
            <div className="text-xs font-medium text-muted-foreground">
              {isArabic ? "معدل الالتزام الكلي بـ SLA" : "Overall SLA Compliance"}
            </div>
            <div className="text-xl font-bold text-foreground">
              {adminKpis.sla_compliance_rate}%
            </div>
            <p className="text-[11px] text-emerald-600">
              {isArabic ? "+4.2% أعلى من المعدل المستهدف (85%)" : "+4.2% above target (85%)"}
            </p>
          </div>
        </div>

        <div className="bg-card border border-border p-4 rounded-xl shadow-xs flex items-center gap-4">
          <div className="p-3 rounded-lg bg-blue-50 text-blue-600 border border-blue-200">
            <Users className="w-5 h-5" />
          </div>
          <div>
            <div className="text-xs font-medium text-muted-foreground">
              {isArabic ? "المواطنون النشطون بالمنظومة" : "Registered Citizens"}
            </div>
            <div className="text-xl font-bold text-foreground">
              {adminKpis.registered_citizens.toLocaleString()}
            </div>
            <p className="text-[11px] text-blue-600">
              {isArabic ? "في كافة مراكز المحافظة" : "Across all governorate centers"}
            </p>
          </div>
        </div>

        <div className="bg-card border border-border p-4 rounded-xl shadow-xs flex items-center gap-4">
          <div className="p-3 rounded-lg bg-indigo-50 text-indigo-600 border border-indigo-200">
            <ThumbsUp className="w-5 h-5" />
          </div>
          <div>
            <div className="text-xs font-medium text-muted-foreground">
              {isArabic ? "إجمالي تأييدات المجتمع" : "Total Civic Upvotes"}
            </div>
            <div className="text-xl font-bold text-foreground">
              {adminKpis.total_upvotes.toLocaleString()}
            </div>
            <p className="text-[11px] text-indigo-600">
              {isArabic ? "مشاركة مجتمعية في الأولويات" : "Community priority signals"}
            </p>
          </div>
        </div>
      </div>

      {/* 2x2 Analytical Charts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* 1. Category Bar Chart */}
        <div className="bg-card border border-border p-5 rounded-2xl shadow-xs space-y-3">
          <div>
            <h3 className="font-bold text-sm text-foreground">
              {t("analytics.category_comparison")}
            </h3>
            <p className="text-xs text-muted-foreground">
              {isArabic
                ? "تحليل نمو أو انخفاض البلاغات مقارنة بالشهر السابق"
                : "Growth vs reduction compared to previous month"}
            </p>
          </div>
          <CategoryBarChart isArabic={isArabic} />
        </div>

        {/* 2. Volume Trend Area Chart */}
        <div className="bg-card border border-border p-5 rounded-2xl shadow-xs space-y-3">
          <div>
            <h3 className="font-bold text-sm text-foreground">
              {t("analytics.volume_trend")}
            </h3>
            <p className="text-xs text-muted-foreground">
              {isArabic
                ? "متابعة التدفق اليومي ونسبة الإنجاز التراكمية"
                : "Daily intake rate vs cumulative resolution"}
            </p>
          </div>
          <VolumeTrendChart isArabic={isArabic} />
        </div>

        {/* 3. SLA Compliance by Authority */}
        <div className="bg-card border border-border p-5 rounded-2xl shadow-xs space-y-3">
          <div>
            <h3 className="font-bold text-sm text-foreground">
              {t("analytics.sla_compliance")}
            </h3>
            <p className="text-xs text-muted-foreground">
              {isArabic
                ? "التزام الجهات الخدمية والشركات بالمدد الزمنية المحددة للحل"
                : "Authority resolution adherence vs service level agreement target"}
            </p>
          </div>
          <SlaComplianceChart isArabic={isArabic} />
        </div>

        {/* 4. Status Distribution Donut Chart */}
        <div className="bg-card border border-border p-5 rounded-2xl shadow-xs space-y-3">
          <div>
            <h3 className="font-bold text-sm text-foreground">
              {t("analytics.status_distribution")}
            </h3>
            <p className="text-xs text-muted-foreground">
              {isArabic
                ? "النسبة المئوية لحالات البلاغات في دورة العمل"
                : "Percentage breakdown across lifecycle states"}
            </p>
          </div>
          <StatusPieChart isArabic={isArabic} />
        </div>
      </div>
    </div>
  );
}
