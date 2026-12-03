"use client";

import React from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutGrid,
  ClipboardList,
  MapPin,
  BarChart3,
  ShieldCheck,
} from "lucide-react";
import { useLanguage } from "@/components/providers/LanguageProvider";

export function Sidebar() {
  const pathname = usePathname();
  const { t, isArabic } = useLanguage();

  const navItems = [
    {
      href: "/",
      label: t("nav.overview"),
      icon: LayoutGrid,
      active: pathname === "/",
    },
    {
      href: "/reports",
      label: t("nav.reports"),
      icon: ClipboardList,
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
    <aside className="hidden lg:flex w-64 ios-glass border-e border-border/70 h-screen sticky top-0 flex-col justify-between z-30 transition-all duration-300">
      <div>
        {/* Brand Header */}
        <div className="h-[72px] flex items-center gap-3 px-5 border-b border-border/60">
          <div className="relative w-11 h-11 rounded-[0.85rem] overflow-hidden shadow-[0_2px_8px_rgba(7,34,59,0.25)]">
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img
              src="/logo.svg"
              alt="Ain El Minya"
              className="w-full h-full object-cover"
            />
          </div>
          <div className="flex flex-col">
            <span className="font-extrabold text-[17px] text-foreground tracking-tight leading-tight">
              {t("appName")}
            </span>
            <span className="text-[11px] font-medium text-muted-foreground">
              {t("governorate")}
            </span>
          </div>
        </div>

        {/* Navigation Menu */}
        <div className="p-4 space-y-1">
          <div className="px-3 py-2 text-[11px] font-semibold text-muted-foreground/80 uppercase tracking-widest">
            {isArabic ? "القائمة الرئيسية" : "Main Menu"}
          </div>

          <nav className="space-y-1">
            {navItems.map((item) => {
              const Icon = item.icon;
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={`flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-[15px] transition-all duration-150 active:scale-[0.98] ${
                    item.active
                      ? "bg-primary text-primary-foreground font-bold shadow-[0_4px_12px_rgba(0,69,73,0.25)]"
                      : "text-foreground/70 font-medium hover:bg-black/[0.04] hover:text-foreground"
                  }`}
                >
                  <Icon
                    className={`w-[18px] h-[18px] shrink-0 ${
                      item.active ? "" : "text-muted-foreground"
                    }`}
                    strokeWidth={item.active ? 2.4 : 2}
                  />
                  <span>{item.label}</span>
                </Link>
              );
            })}
          </nav>
        </div>
      </div>

      {/* Footer Info */}
      <div className="p-4 space-y-2">
        <div className="rounded-2xl bg-primary/[0.07] p-3.5 text-xs text-foreground/80">
          <div className="flex items-center gap-2 font-bold mb-1 text-primary">
            <ShieldCheck className="w-4 h-4" />
            <span>{isArabic ? "منظومة عين المنيا" : "Ain El Minya System"}</span>
          </div>
          <p className="text-[11px] leading-relaxed text-muted-foreground">
            {isArabic
              ? "متابعة بلاغات المواطنين والتحقق الذكي بالذكاء الاصطناعي."
              : "Citizen incident tracking with multimodal AI verification."}
          </p>
        </div>
        <div className="text-[10px] text-center text-muted-foreground/70 pt-1">
          v1.0.0 &copy; 2026 {t("governorate")}
        </div>
      </div>
    </aside>
  );
}
