"use client";

import React from "react";
import {
  Bell,
  Globe,
  User,
  ShieldCheck,
  Search,
  Activity,
} from "lucide-react";
import { useLanguage } from "@/components/providers/LanguageProvider";

interface HeaderProps {
  title?: string;
  subtitle?: string;
}

export function Header({ title, subtitle }: HeaderProps) {
  const { locale, toggleLocale, t, isArabic } = useLanguage();

  return (
    <header className="h-16 bg-card border-b border-border sticky top-0 z-20 px-6 flex items-center justify-between shadow-xs">
      {/* Title & Subtitle */}
      <div>
        {title ? (
          <div>
            <h1 className="text-lg font-bold text-foreground leading-tight">
              {title}
            </h1>
            {subtitle && (
              <p className="text-xs text-muted-foreground">{subtitle}</p>
            )}
          </div>
        ) : (
          <div className="flex items-center gap-2 text-xs text-emerald-700 bg-emerald-50 dark:bg-emerald-950/40 px-2.5 py-1 rounded-full border border-emerald-200 dark:border-emerald-800">
            <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
            <span className="font-medium">
              {isArabic ? "النظام يعمل بكفاءة - خادم المنيا الرئيسي" : "System Live - El Minya Primary Server"}
            </span>
          </div>
        )}
      </div>

      {/* Right Controls */}
      <div className="flex items-center gap-3">
        {/* Language Switcher */}
        <button
          onClick={toggleLocale}
          className="flex items-center gap-2 px-3 py-1.5 rounded-lg border border-border bg-background hover:bg-muted text-xs font-semibold text-foreground transition-colors shadow-xs"
          title={isArabic ? "التحويل للإنجليزية" : "Switch to Arabic"}
        >
          <Globe className="w-3.5 h-3.5 text-primary" />
          <span>{locale === "ar" ? "English" : "العربية"}</span>
        </button>

        {/* Notifications */}
        <div className="relative">
          <button
            className="p-2 rounded-lg border border-border bg-background hover:bg-muted text-muted-foreground hover:text-foreground transition-colors relative"
            title={t("notifications")}
          >
            <Bell className="w-4 h-4" />
            <span className="absolute -top-1 -end-1 w-2.5 h-2.5 bg-red-500 rounded-full ring-2 ring-card" />
          </button>
        </div>

        {/* User Info */}
        <div className="flex items-center gap-2 ps-3 border-s border-border">
          <div className="w-8 h-8 rounded-full bg-primary/10 border border-primary/20 flex items-center justify-center text-primary font-bold text-xs">
            <User className="w-4 h-4" />
          </div>
          <div className="hidden md:flex flex-col text-start">
            <span className="text-xs font-bold text-foreground">
              {t("admin_user")}
            </span>
            <span className="text-[10px] text-muted-foreground">
              {isArabic ? "ديوان عام المحافظة" : "Governorate HQ"}
            </span>
          </div>
        </div>
      </div>
    </header>
  );
}
