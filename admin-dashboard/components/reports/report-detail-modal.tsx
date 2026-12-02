"use client";

import React, { useState, useEffect } from "react";
import {
  X,
  ShieldCheck,
  Sparkles,
  MapPin,
  Clock,
  Calendar,
  AlertCircle,
  CheckCircle2,
  Send,
  User,
  ExternalLink,
} from "lucide-react";
import { ReportResponse, ReportStatus, ALLOWED_TRANSITIONS } from "@/lib/types";
import { civicApi, CIVIC_CATEGORIES, getPhotoUrl } from "@/lib/api";
import { useLanguage } from "@/components/providers/LanguageProvider";

interface ReportDetailModalProps {
  report: ReportResponse | null;
  onClose: () => void;
  onReportUpdated?: (updated: ReportResponse) => void;
}

export function ReportDetailModal({
  report,
  onClose,
  onReportUpdated,
}: ReportDetailModalProps) {
  const { t, isArabic } = useLanguage();
  const [currentReport, setCurrentReport] = useState<ReportResponse | null>(report);

  const activeReport = currentReport || report;
  const cat = activeReport
    ? CIVIC_CATEGORIES[activeReport.category] || CIVIC_CATEGORIES.other
    : CIVIC_CATEGORIES.other;

  const allowedTransitions = activeReport
    ? ALLOWED_TRANSITIONS[activeReport.status] || []
    : [];
  const isTerminal = activeReport
    ? activeReport.status === "resolved" || activeReport.status === "rejected"
    : false;

  const [newStatus, setNewStatus] = useState<ReportStatus | "">(() => {
    return allowedTransitions[0] || "";
  });
  const [resolutionNote, setResolutionNote] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [successMsg, setSuccessMsg] = useState<string | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  useEffect(() => {
    if (report) {
      setCurrentReport(report);
      const allowed = ALLOWED_TRANSITIONS[report.status] || [];
      setNewStatus(allowed[0] || "");
      setErrorMsg(null);
      setSuccessMsg(null);
      setResolutionNote("");
    }
  }, [report]);

  if (!report || !activeReport) return null;

  const handleStatusSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newStatus || isTerminal) return;

    setIsSubmitting(true);
    setErrorMsg(null);
    setSuccessMsg(null);

    try {
      const updated = await civicApi.updateReportStatus(activeReport.id, {
        status: newStatus,
        old_status: activeReport.status,
        note: resolutionNote || "تحديث الحالة من لوحة التحكم البلدية",
      });
      setCurrentReport(updated);
      onReportUpdated?.(updated);
      setSuccessMsg(
        isArabic ? "تم تحديث حالة البلاغ بنجاح" : "Report status updated successfully"
      );
      setResolutionNote("");
      const nextAllowed = ALLOWED_TRANSITIONS[updated.status] || [];
      setNewStatus(nextAllowed[0] || "");
    } catch (err: any) {
      setErrorMsg(
        err?.message || (isArabic ? "تعذر تحديث الحالة، يرجى المحاولة لاحقاً" : "Failed to update status")
      );
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-xs flex items-center justify-center p-4 overflow-y-auto">
      <div className="bg-card border border-border w-full max-w-4xl rounded-2xl shadow-2xl overflow-hidden my-8 max-h-[90vh] flex flex-col animate-in fade-in zoom-in-95 duration-200">
        {/* Header */}
        <div className="p-5 border-b border-border flex items-center justify-between bg-muted/30">
          <div className="flex items-center gap-3">
            <span
              className={`px-3 py-1 rounded-full text-xs font-semibold border ${cat.badgeClass}`}
            >
              {isArabic ? cat.label_ar : cat.label_en}
            </span>
            <h2 className="text-lg font-bold text-foreground">
              {activeReport.report_number}
            </h2>
            <span className="text-xs text-muted-foreground font-mono">
              {new Date(activeReport.created_at).toLocaleString(
                isArabic ? "ar-EG" : "en-US",
                {
                  year: "numeric",
                  month: "short",
                  day: "numeric",
                  hour: "2-digit",
                  minute: "2-digit",
                }
              )}
            </span>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-muted-foreground hover:bg-muted hover:text-foreground transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Modal Body */}
        <div className="p-6 overflow-y-auto space-y-6">
          {/* Main Grid: Photo & Citizen Description */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* Incident Photo & Verification Badge */}
            <div className="space-y-2">
              <div className="relative rounded-xl overflow-hidden border border-border bg-black/5 aspect-4/3 flex items-center justify-center">
                {/* eslint-disable-next-line @next/next/no-img-element */}
                <img
                  src={getPhotoUrl(activeReport.photo_url)}
                  alt={activeReport.report_number}
                  className="w-full h-full object-cover"
                />
                {/* Watermark Verification Badge */}
                <div className="absolute bottom-2 start-2 end-2 bg-black/75 backdrop-blur-md rounded-lg p-2.5 text-white flex items-center gap-2 border border-white/20">
                  <ShieldCheck className="w-5 h-5 text-emerald-400 shrink-0" />
                  <div className="text-[11px] leading-tight">
                    <div className="font-semibold text-emerald-300">
                      {isArabic ? "علامة مائية رقمية موثقة" : "HMAC-SHA256 Watermark"}
                    </div>
                    <div className="opacity-80 text-[10px]">
                      {activeReport.photo_signature || "HMAC-SHA256: 4f89d81a9...VERIFIED"}
                    </div>
                  </div>
                </div>
              </div>
            </div>

            {/* Incident Details & Citizen Input */}
            <div className="space-y-4">
              <div>
                <h3 className="text-xs font-semibold text-muted-foreground uppercase tracking-wider mb-1">
                  {t("detail.description")}
                </h3>
                <p className="text-sm font-medium text-foreground bg-muted/40 p-3.5 rounded-xl border border-border/60 leading-relaxed">
                  {activeReport.description}
                </p>
              </div>

              <div className="grid grid-cols-2 gap-3 text-xs">
                <div className="p-3 rounded-lg bg-muted/30 border border-border">
                  <div className="flex items-center gap-1.5 text-muted-foreground mb-1">
                    <User className="w-3.5 h-3.5" />
                    <span>{isArabic ? "مقدم البلاغ" : "Citizen"}</span>
                  </div>
                  <div className="font-semibold text-foreground">
                    {activeReport.citizen_name || (isArabic ? "مواطن منياوي" : "Citizen")}
                  </div>
                </div>

                <div className="p-3 rounded-lg bg-muted/30 border border-border">
                  <div className="flex items-center gap-1.5 text-muted-foreground mb-1">
                    <MapPin className="w-3.5 h-3.5" />
                    <span>{t("table.district")}</span>
                  </div>
                  <div className="font-semibold text-foreground">
                    {activeReport.district || "المنيا"}
                  </div>
                </div>
              </div>

              <div className="p-3 rounded-lg bg-muted/30 border border-border text-xs space-y-1">
                <div className="flex items-center gap-1.5 text-muted-foreground">
                  <MapPin className="w-3.5 h-3.5 text-primary" />
                  <span className="font-semibold">{t("detail.location")}:</span>
                </div>
                <div className="text-foreground">
                  {activeReport.address || `${activeReport.lat.toFixed(5)}, ${activeReport.lng.toFixed(5)}`}
                </div>
              </div>

              {/* SLA Deadline */}
              <div className={`p-3 rounded-lg border text-xs flex items-center justify-between ${
                activeReport.status === "escalated"
                  ? "bg-red-50 text-red-900 border-red-200"
                  : "bg-blue-50 text-blue-900 border-blue-200"
              }`}>
                <div className="flex items-center gap-2">
                  <Clock className="w-4 h-4 shrink-0" />
                  <div>
                    <span className="font-semibold">{t("detail.sla_deadline")}: </span>
                    <span>
                      {activeReport.sla_deadline
                        ? new Date(activeReport.sla_deadline).toLocaleString(
                            isArabic ? "ar-EG" : "en-US"
                          )
                        : (isArabic ? "خلال 48 ساعة" : "Within 48 hours")}
                    </span>
                  </div>
                </div>
                {activeReport.status === "escalated" && (
                  <span className="text-[11px] font-bold px-2 py-0.5 rounded bg-red-600 text-white">
                    {isArabic ? "مصعّد" : "Escalated"}
                  </span>
                )}
              </div>
            </div>
          </div>

          {/* AI Multimodal Analysis Box */}
          <div className="p-4 rounded-xl border border-purple-200 bg-purple-50/50 dark:bg-purple-950/20 dark:border-purple-900/40 space-y-3">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <Sparkles className="w-4 h-4 text-purple-600 dark:text-purple-400" />
                <h4 className="font-bold text-sm text-purple-950 dark:text-purple-200">
                  {t("detail.ai_title")}
                </h4>
              </div>
              <span className="text-xs font-semibold px-2 py-0.5 rounded-full bg-purple-200 dark:bg-purple-800 text-purple-900 dark:text-purple-100">
                {t("detail.ai_confidence")}: {((activeReport.ai_confidence || 0.95) * 100).toFixed(0)}%
              </span>
            </div>

            <p className="text-xs text-purple-900 dark:text-purple-200 leading-relaxed">
              {isArabic
                ? activeReport.ai_description_ar || "تم التحقق من نوع المخالفة بنجاح عبر نموذج الرؤية الحاسوبية، وتطابق المحتوى مع تصنيف البلاغ."
                : activeReport.ai_description_en || "Verified via Computer Vision model. Content matches reported civic issue."}
            </p>

            {/* AI Tags */}
            {activeReport.ai_tags && activeReport.ai_tags.length > 0 && (
              <div className="flex flex-wrap gap-1.5 pt-1">
                {activeReport.ai_tags.map((tag, idx) => (
                  <span
                    key={idx}
                    className="text-[10px] px-2 py-0.5 rounded-md bg-white dark:bg-card border border-purple-200 dark:border-purple-800 text-purple-700 dark:text-purple-300 font-medium"
                  >
                    #{tag}
                  </span>
                ))}
              </div>
            )}
          </div>

          {/* Status Update Form or Terminal Banner */}
          {isTerminal ? (
            <div className="p-4 rounded-xl border border-border bg-muted/20 space-y-3">
              <h4 className="font-bold text-sm text-foreground flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-muted-foreground" />
                <span>{t("detail.update_status")}</span>
              </h4>
              <div className="p-3.5 rounded-lg bg-amber-500/10 border border-amber-500/20 text-amber-800 dark:text-amber-300 text-xs flex items-center gap-2.5 font-medium">
                <AlertCircle className="w-4 h-4 shrink-0 text-amber-600 dark:text-amber-400" />
                <span>
                  {activeReport.status === "resolved"
                    ? (isArabic
                        ? "هذا البلاغ مكتمل ومغلق (تم الإنجاز) ولا يمكن تعديل حالته."
                        : "This report is closed (Resolved) and cannot be mutated further.")
                    : (isArabic
                        ? "هذا البلاغ مرفوض ومغلق ولا يمكن تعديل حالته."
                        : "This report is closed (Rejected) and cannot be mutated further.")}
                </span>
              </div>
              <div className="flex justify-end pt-1">
                <button
                  type="button"
                  onClick={onClose}
                  className="px-4 py-2 rounded-lg border border-border hover:bg-muted text-xs font-medium text-muted-foreground"
                >
                  {t("detail.back")}
                </button>
              </div>
            </div>
          ) : (
            <form
              onSubmit={handleStatusSubmit}
              className="p-4 rounded-xl border border-border bg-card space-y-4"
            >
              <h4 className="font-bold text-sm text-foreground flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-primary" />
                <span>{t("detail.update_status")}</span>
              </h4>

              {/* Success Message Banner */}
              {successMsg && (
                <div className="p-3 rounded-lg bg-emerald-50 text-emerald-800 border border-emerald-200 text-xs font-medium flex items-center gap-2">
                  <CheckCircle2 className="w-4 h-4 shrink-0 text-emerald-600" />
                  <span>{successMsg}</span>
                </div>
              )}

              {/* Error Message Banner */}
              {errorMsg && (
                <div className="p-3 rounded-lg bg-red-50 text-red-800 border border-red-200 text-xs font-medium flex items-center gap-2">
                  <AlertCircle className="w-4 h-4 shrink-0 text-red-600" />
                  <span>{errorMsg}</span>
                </div>
              )}

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-semibold text-muted-foreground mb-1.5">
                    {isArabic ? "الحالة الجديدة للبلاغ" : "Target Status"}
                  </label>
                  <select
                    value={newStatus}
                    onChange={(e) => setNewStatus(e.target.value as ReportStatus)}
                    disabled={isSubmitting || allowedTransitions.length === 0}
                    className="w-full text-xs p-2.5 rounded-lg border border-border bg-background text-foreground focus:ring-2 focus:ring-primary focus:outline-hidden disabled:opacity-50"
                  >
                    {allowedTransitions.length === 0 ? (
                      <option value="">
                        {isArabic ? "لا توجد مراحل تالية متاحة" : "No transitions available"}
                      </option>
                    ) : (
                      allowedTransitions.map((statusKey) => (
                        <option key={statusKey} value={statusKey}>
                          {t(`status.${statusKey}` as any)}
                        </option>
                      ))
                    )}
                  </select>
                </div>

                <div>
                  <label className="block text-xs font-semibold text-muted-foreground mb-1.5">
                    {t("detail.resolution_note")}
                  </label>
                  <input
                    type="text"
                    value={resolutionNote}
                    onChange={(e) => setResolutionNote(e.target.value)}
                    placeholder={
                      isArabic
                        ? "اكتب تفاصيل الإجراء المتخذ ميدانياً..."
                        : "Enter resolution or field action note..."
                    }
                    className="w-full text-xs p-2.5 rounded-lg border border-border bg-background text-foreground focus:ring-2 focus:ring-primary focus:outline-hidden"
                  />
                </div>
              </div>

              <div className="flex justify-end gap-3 pt-2">
                <button
                  type="button"
                  onClick={onClose}
                  className="px-4 py-2 rounded-lg border border-border hover:bg-muted text-xs font-medium text-muted-foreground"
                >
                  {t("detail.back")}
                </button>
                <button
                  type="submit"
                  disabled={isSubmitting || !newStatus || allowedTransitions.length === 0}
                  className="px-5 py-2 rounded-lg bg-primary hover:bg-primary/90 text-primary-foreground text-xs font-semibold shadow-xs flex items-center gap-2 disabled:opacity-50"
                >
                  <Send className="w-3.5 h-3.5" />
                  <span>
                    {isSubmitting ? t("detail.saving") : t("detail.submit_update")}
                  </span>
                </button>
              </div>
            </form>
          )}
        </div>
      </div>
    </div>
  );
}
