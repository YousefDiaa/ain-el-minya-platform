"use client";

import React from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard,
  FileSpreadsheet,
  MapPin,
  BarChart3,
  Building2,
  Users,
  Settings,
  ShieldAlert,
} from "lucide-react";
import { useLanguage } from "@/components/providers/LanguageProvider";

export function Sidebar() {
  const pathname = usePathname();
  const { t, isArabic } = useLanguage();

  const navItems = [
    {
      href: "/",
      label: t("nav.overview"),
      icon: LayoutDashboard,
      active: pathname === "/",
    },
    {
      href: "/reports",
      label: t("nav.reports"),
      icon: FileSpreadsheet,
      active: pathname.startsWith("/reports"),
    },
    {
      href: "/map",
      label: t("nav.map"),
      icon: MapPin,
      active: pathname.startsWith("/map"),
    },
    {
      href: "/analytics",
      label: t("nav.analytics"),
      icon: BarChart3,
      active: pathname.startsWith("/analytics"),
    },
  ];

  return (
    <aside className="w-64 bg-card border-e border-border h-screen sticky top-0 flex flex-col justify-between z-30 transition-all duration-300">
      <div>
        {/* Brand Header */}
        <div className="h-16 flex items-center gap-3 px-6 border-b border-border">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-blue-700 to-sky-500 flex items-center justify-center text-white shadow-md shadow-blue-500/20">
            <Building2 className="w-5 h-5" />
          </div>
          <div className="flex flex-col">
            <span className="font-bold text-base text-foreground tracking-tight">
              {t("appName")}
            </span>
            <span className="text-[11px] font-medium text-muted-foreground">
              {t("governorate")}
            </span>
          </div>
        </div>

        {/* Navigation Menu */}
        <div className="p-4 space-y-1">
          <div className="px-3 py-2 text-[11px] font-semibold text-muted-foreground uppercase tracking-wider">
            {isArabic ? "القائمة الرئيسية" : "Main Menu"}
          </div>

          <nav className="space-y-1">
            {navItems.map((item) => {
              const Icon = item.icon;
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={`flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                    item.active
                      ? "bg-primary text-primary-foreground shadow-sm"
                      : "text-muted-foreground hover:bg-muted hover:text-foreground"
                  }`}
                >
                  <Icon className="w-4 h-4 shrink-0" />
                  <span>{item.label}</span>
                </Link>
              );
            })}
          </nav>
        </div>
      </div>

      {/* Footer Info */}
      <div className="p-4 border-t border-border space-y-2">
        <div className="rounded-lg bg-blue-50 dark:bg-blue-950/40 p-3 border border-blue-200 dark:border-blue-800 text-xs text-blue-900 dark:text-blue-200">
          <div className="flex items-center gap-2 font-semibold mb-1">
            <ShieldAlert className="w-4 h-4 text-blue-600 dark:text-blue-400" />
            <span>{isArabic ? "منظومة عين المنيا" : "Ain El Minya System"}</span>
          </div>
          <p className="text-[11px] opacity-90 leading-relaxed">
            {isArabic
              ? "متابعة بلاغات المواطنين والتحقق الذكي بالذكاء الاصطناعي."
              : "Citizen incident tracking with multimodal AI verification."}
          </p>
        </div>
        <div className="text-[10px] text-center text-muted-foreground pt-1">
          v1.0.0 &copy; 2026 {t("governorate")}
        </div>
      </div>
    </aside>
  );
}
