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
      subtext: isArabic ? "كل البلاغات المسجلة" : "All recorded reports",
      icon: FileText,
      color: "text-white bg-[#0A84FF] shadow-[0_3px_10px_rgba(10,132,255,0.4)]",
    },
    {
      id: "resolved",
      label: isArabic ? "تم الحل بنجاح" : "Resolved Reports",
      value: `${kpis.resolved_count} (${kpis.resolved_percentage}%)`,
      subtext: isArabic ? "من إجمالي البلاغات" : "Of all reports",
      icon: CheckCircle2,
      color: "text-white bg-[#30D158] shadow-[0_3px_10px_rgba(48,209,88,0.4)]",
    },
    {
      id: "pending",
      label: isArabic ? "قيد المعالجة" : "Pending / In Progress",
      value: kpis.pending_count.toLocaleString(),
      subtext: isArabic ? "بلاغات نشطة ميدانياً" : "Active field tickets",
      icon: Clock,
      color: "text-white bg-[#FF9F0A] shadow-[0_3px_10px_rgba(255,159,10,0.4)]",
    },
    {
      id: "escalated",
      label: isArabic ? "بلاغات مصعدة (حرج)" : "Escalated (Critical)",
      value: kpis.escalated_count.toLocaleString(),
      subtext: isArabic ? "تجاوزت مهلة SLA" : "Breached SLA deadline",
      icon: AlertTriangle,
      color: "text-white bg-[#FF453A] shadow-[0_3px_10px_rgba(255,69,58,0.4)]",
      alert: kpis.escalated_count > 0,
    },
    {
      id: "resolution_time",
      label: isArabic ? "متوسط وقت المعالجة" : "Avg. Resolution Time",
      value: isArabic ? `${kpis.avg_resolution_hours} ساعة` : `${kpis.avg_resolution_hours} hrs`,
      subtext: isArabic ? "مقارنة بالهدف (48 س)" : "Target: 48 hours",
      icon: Timer,
      color: "text-white bg-[#5E5CE6] shadow-[0_3px_10px_rgba(94,92,230,0.4)]",
    },
    {
      id: "ai_accuracy",
      label: isArabic ? "دقة الذكاء الاصطناعي" : "AI Vision Accuracy",
      value: `${kpis.ai_accuracy}%`,
      subtext: isArabic ? "تصنيف وتوجيه آلي" : "Auto classification",
      icon: Sparkles,
      color: "text-white bg-[#BF5AF2] shadow-[0_3px_10px_rgba(191,90,242,0.4)]",
    },
  ];

  return (
    <div className="grid grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-3 sm:gap-4">
      {cards.map((c) => {
        const IconComponent = c.icon;
        return (
          <div
            key={c.id}
            className={`p-3 sm:p-4 ios-card hover:shadow-[0_4px_20px_rgba(0,0,0,0.09)] hover:-translate-y-0.5 transition-all duration-200 relative overflow-hidden ${
              c.alert ? "ring-2 ring-[#FF453A]/60" : ""
            }`}
          >
            <div className="flex items-center justify-between mb-2">
              <span className="text-[11px] sm:text-xs font-semibold text-muted-foreground line-clamp-1">
                {c.label}
              </span>
              <div className={`ios-squircle-icon ${c.color}`}>
                <IconComponent className="w-4 h-4" strokeWidth={2.2} />
              </div>
            </div>
            <div className="text-[20px] sm:text-[26px] font-extrabold tracking-tight text-foreground leading-tight">
              {c.value}
            </div>
            <p className="text-[11px] sm:text-xs text-muted-foreground mt-1 line-clamp-2">{c.subtext}</p>
          </div>
        );
      })}
    </div>
  );
}
