"use client";

import React from "react";
import { Bell, Globe, Moon, Sun, User } from "lucide-react";
import { useLanguage } from "@/components/providers/LanguageProvider";
import { useTheme } from "@/components/providers/ThemeProvider";

interface HeaderProps {
  title?: string;
  subtitle?: string;
}

export function Header({ title, subtitle }: HeaderProps) {
  const { locale, toggleLocale, t, isArabic } = useLanguage();
  const { resolved, toggle: toggleTheme } = useTheme();

  return (
    <header className="h-[60px] sm:h-[68px] ios-glass border-b border-border/70 sticky top-0 z-20 px-3 sm:px-6 flex items-center justify-between gap-2">
      {/* Title & Subtitle */}
      <div className="min-w-0 flex-1 pe-1">
        {title ? (
          <div>
            <h1 className="text-[16px] sm:text-[22px] font-extrabold text-foreground tracking-tight leading-tight truncate">
              {title}
            </h1>
            {subtitle && (
              <p className="text-[11px] sm:text-xs text-muted-foreground mt-0.5 truncate">{subtitle}</p>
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
      <div className="flex items-center gap-1.5 sm:gap-2.5 shrink-0">
        {/* Language Switcher */}
        <button
          onClick={toggleLocale}
          className="flex items-center gap-1.5 px-2.5 sm:px-3.5 py-2 rounded-full bg-secondary/80 hover:bg-secondary text-xs font-bold text-foreground transition-all active:scale-95"
          title={isArabic ? "التحويل للإنجليزية" : "Switch to Arabic"}
        >
          <Globe className="w-3.5 h-3.5 text-primary" />
          <span className="hidden sm:inline">{locale === "ar" ? "English" : "العربية"}</span>
        </button>

        {/* Light / dark toggle */}
        <button
          onClick={toggleTheme}
          aria-label={resolved === "dark" ? "الوضع الفاتح" : "الوضع الليلي"}
          title={resolved === "dark" ? "الوضع الفاتح" : "الوضع الليلي"}
          className="w-9 h-9 rounded-full bg-secondary/80 hover:bg-secondary text-foreground/70 hover:text-foreground transition-all active:scale-95 flex items-center justify-center"
        >
          {resolved === "dark" ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
        </button>

        {/* Notifications */}
        <button
          className="w-9 h-9 rounded-full bg-secondary/80 hover:bg-secondary text-foreground/70 hover:text-foreground transition-all active:scale-95 relative flex items-center justify-center"
          title={t("notifications")}
        >
          <Bell className="w-4 h-4" />
          <span className="absolute top-1.5 end-1.5 w-2 h-2 bg-red-500 rounded-full ring-2 ring-card" />
        </button>

        {/* User Info */}
        <div className="hidden sm:flex items-center gap-2.5 ps-2.5">
          <div className="w-9 h-9 rounded-full bg-gradient-to-br from-primary to-[#0F5E63] flex items-center justify-center text-primary-foreground shadow-[0_2px_8px_rgba(0,69,73,0.28)]">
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
