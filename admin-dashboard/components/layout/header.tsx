"use client";

import React from "react";
import { Bell, Globe, User } from "lucide-react";
import { useLanguage } from "@/components/providers/LanguageProvider";

interface HeaderProps {
  title?: string;
  subtitle?: string;
}

export function Header({ title, subtitle }: HeaderProps) {
  const { locale, toggleLocale, t, isArabic } = useLanguage();

  return (
    <header className="h-[68px] ios-glass border-b border-black/[0.06] sticky top-0 z-20 px-6 flex items-center justify-between">
      {/* Title & Subtitle */}
      <div>
        {title ? (
          <div>
            <h1 className="text-[22px] font-extrabold text-foreground tracking-tight leading-tight">
              {title}
            </h1>
            {subtitle && (
              <p className="text-xs text-muted-foreground mt-0.5">{subtitle}</p>
            )}
          </div>
        ) : (
          <div className="flex items-center gap-2 text-xs text-emerald-700 bg-emerald-500/10 px-3 py-1.5 rounded-full">
            <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
            <span className="font-semibold">
              {isArabic
                ? "النظام يعمل بكفاءة - خادم المنيا الرئيسي"
                : "System Live - El Minya Primary Server"}
            </span>
          </div>
        )}
      </div>

      {/* Right Controls */}
      <div className="flex items-center gap-2.5">
        {/* Language Switcher */}
        <button
          onClick={toggleLocale}
          className="flex items-center gap-1.5 px-3.5 py-2 rounded-full bg-secondary/80 hover:bg-secondary text-xs font-bold text-foreground transition-all active:scale-95"
          title={isArabic ? "التحويل للإنجليزية" : "Switch to Arabic"}
        >
          <Globe className="w-3.5 h-3.5 text-primary" />
          <span>{locale === "ar" ? "English" : "العربية"}</span>
        </button>

        {/* Notifications */}
        <button
          className="w-9 h-9 rounded-full bg-secondary/80 hover:bg-secondary text-foreground/70 hover:text-foreground transition-all active:scale-95 relative flex items-center justify-center"
          title={t("notifications")}
        >
          <Bell className="w-4 h-4" />
          <span className="absolute top-1.5 end-1.5 w-2 h-2 bg-red-500 rounded-full ring-2 ring-white" />
        </button>

        {/* User Info */}
        <div className="flex items-center gap-2.5 ps-2.5">
          <div className="w-9 h-9 rounded-full bg-gradient-to-br from-primary to-sky-400 flex items-center justify-center text-white shadow-[0_2px_8px_rgba(0,122,255,0.35)]">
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
