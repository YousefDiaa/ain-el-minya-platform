"use client";

import React from "react";
import {
  FileText,
  CheckCircle2,
  Clock,
  AlertTriangle,
  Timer,
  Sparkles,
} from "lucide-react";
import { DashboardKPIResponse } from "@/lib/types";

interface KpiCardsProps {
  kpis: DashboardKPIResponse;
  isArabic?: boolean;
}

export function KpiCards({ kpis, isArabic = true }: KpiCardsProps) {
  const cards = [
    {
      id: "total",
      label: isArabic ? "إجمالي البلاغات" : "Total Reports",
      value: kpis.total_reports.toLocaleString(),
      subtext: isArabic ? "+14% هذا الشهر" : "+14% this month",
      icon: FileText,
      color: "text-blue-600 bg-blue-50 dark:bg-blue-950/40 border-blue-200 dark:border-blue-800",
    },
    {
      id: "resolved",
      label: isArabic ? "تم الحل بنجاح" : "Resolved Reports",
      value: `${kpis.resolved_count} (${kpis.resolved_percentage}%)`,
      subtext: isArabic ? "معدل إنجاز متميز" : "High completion rate",
      icon: CheckCircle2,
      color: "text-emerald-600 bg-emerald-50 dark:bg-emerald-950/40 border-emerald-200 dark:border-emerald-800",
    },
    {
      id: "pending",
      label: isArabic ? "قيد المعالجة" : "Pending / In Progress",
      value: kpis.pending_count.toLocaleString(),
      subtext: isArabic ? "بلاغات نشطة ميدانياً" : "Active field tickets",
      icon: Clock,
      color: "text-amber-600 bg-amber-50 dark:bg-amber-950/40 border-amber-200 dark:border-amber-800",
    },
    {
      id: "escalated",
      label: isArabic ? "بلاغات مصعدة (حرج)" : "Escalated (Critical)",
      value: kpis.escalated_count.toLocaleString(),
      subtext: isArabic ? "تجاوزت مهلة SLA" : "Breached SLA deadline",
      icon: AlertTriangle,
      color: "text-red-600 bg-red-50 dark:bg-red-950/40 border-red-200 dark:border-red-800",
      alert: kpis.escalated_count > 0,
    },
    {
      id: "resolution_time",
      label: isArabic ? "متوسط وقت المعالجة" : "Avg. Resolution Time",
      value: isArabic ? `${kpis.avg_resolution_hours} ساعة` : `${kpis.avg_resolution_hours} hrs`,
      subtext: isArabic ? "مقارنة بالهدف (48 س)" : "Target: 48 hours",
      icon: Timer,
      color: "text-indigo-600 bg-indigo-50 dark:bg-indigo-950/40 border-indigo-200 dark:border-indigo-800",
    },
    {
      id: "ai_accuracy",
      label: isArabic ? "دقة الذكاء الاصطناعي" : "AI Vision Accuracy",
      value: `${kpis.ai_accuracy}%`,
      subtext: isArabic ? "تصنيف وتوجيه آلي" : "Auto classification",
      icon: Sparkles,
      color: "text-purple-600 bg-purple-50 dark:bg-purple-950/40 border-purple-200 dark:border-purple-800",
    },
  ];

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4">
      {cards.map((c) => {
        const IconComponent = c.icon;
        return (
          <div
            key={c.id}
            className={`p-4 rounded-xl border bg-card shadow-xs hover:shadow-md transition-shadow relative overflow-hidden ${
              c.alert ? "border-red-300 ring-1 ring-red-400" : ""
            }`}
          >
            <div className="flex items-center justify-between mb-2">
              <span className="text-xs font-semibold text-muted-foreground line-clamp-1">
                {c.label}
              </span>
              <div className={`p-2 rounded-lg border ${c.color}`}>
                <IconComponent className="w-4 h-4" />
              </div>
            </div>
            <div className="text-2xl font-bold tracking-tight text-foreground">
              {c.value}
            </div>
            <p className="text-xs text-muted-foreground mt-1">{c.subtext}</p>
          </div>
        );
      })}
    </div>
  );
}
