"use client";

import React from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { BarChart3, ClipboardList, LayoutGrid, MapPin } from "lucide-react";
import { useLanguage } from "@/components/providers/LanguageProvider";

/** Bottom tab bar for phones and small tablets; the sidebar takes over from lg. */
export function MobileNav() {
  const pathname = usePathname();
  const { t } = useLanguage();

  const items = [
    { href: "/", label: t("nav.overview"), icon: LayoutGrid, active: pathname === "/" },
    {
      href: "/reports",
      label: t("nav.reports"),
      icon: ClipboardList,
      active: pathname.startsWith("/reports"),
    },
    { href: "/map", label: t("nav.map"), icon: MapPin, active: pathname.startsWith("/map") },
    {
      href: "/analytics",
      label: t("nav.analytics"),
      icon: BarChart3,
      active: pathname.startsWith("/analytics"),
    },
  ];

  return (
    <nav
      aria-label="التنقل الرئيسي"
      className="lg:hidden fixed bottom-0 inset-x-0 z-40 border-t border-border/70 bg-card/90 backdrop-blur-xl"
    >
      <div className="flex items-stretch justify-around px-2 pb-[env(safe-area-inset-bottom)]">
        {items.map(item => {
          const Icon = item.icon;
          return (
            <Link
              key={item.href}
              href={item.href}
              className={`flex flex-1 flex-col items-center gap-1 py-2.5 text-[11px] font-semibold transition-colors ${
                item.active ? "text-primary" : "text-muted-foreground hover:text-foreground"
              }`}
            >
              <Icon className="w-5 h-5" />
              <span>{item.label}</span>
            </Link>
          );
        })}
      </div>
    </nav>
  );
}
