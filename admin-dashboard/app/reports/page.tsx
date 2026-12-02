"use client";

import React, { useEffect, useState } from "react";
import { Header } from "@/components/layout/header";
import { ReportsTable } from "@/components/reports/reports-table";
import { ReportResponse } from "@/lib/types";
import { civicApi } from "@/lib/api";
import { MOCK_REPORTS } from "@/lib/mock-data";
import { useLanguage } from "@/components/providers/LanguageProvider";

export default function ReportsPage() {
  const { t, isArabic } = useLanguage();
  const [reports, setReports] = useState<ReportResponse[]>(MOCK_REPORTS);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function loadReports() {
      try {
        const data = await civicApi.getReports();
        setReports(data);
      } catch (err) {
        console.error("Failed to load reports:", err);
      } finally {
        setLoading(false);
      }
    }
    loadReports();
    const interval = setInterval(loadReports, 5000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="space-y-6">
      <Header
        title={t("nav.reports")}
        subtitle={
          isArabic
            ? "استعراض وإدارة جميع بلاغات المواطنين والتحكم في دورة حياة البلاغ"
            : "Review, filter, and manage citizen reports and operational workflows"
        }
      />

      <ReportsTable initialReports={reports} />
    </div>
  );
}
