"use client";

import React, { useCallback, useEffect, useRef, useState } from "react";
import { Bell, CheckCheck, Inbox } from "lucide-react";
import { AdminNotification, notificationsApi } from "@/lib/api";
import { useLanguage } from "@/components/providers/LanguageProvider";

/** Bell with the real unread count and the staff account's notification list. */
export function NotificationsBell() {
  const { isArabic } = useLanguage();
  const [items, setItems] = useState<AdminNotification[]>([]);
  const [open, setOpen] = useState(false);
  const [loading, setLoading] = useState(true);
  const boxRef = useRef<HTMLDivElement>(null);

  const load = useCallback(async () => {
    const data = await notificationsApi.list();
    setItems(Array.isArray(data) ? data : []);
    setLoading(false);
  }, []);

  useEffect(() => {
    load();
    const timer = setInterval(load, 60000);
    return () => clearInterval(timer);
  }, [load]);

  useEffect(() => {
    const onClickOutside = (event: MouseEvent) => {
      if (boxRef.current && !boxRef.current.contains(event.target as Node)) {
        setOpen(false);
      }
    };
    document.addEventListener("mousedown", onClickOutside);
    return () => document.removeEventListener("mousedown", onClickOutside);
  }, []);

  const unread = items.filter((item) => !item.is_read).length;

  const markRead = async (id: string) => {
    setItems((prev) => prev.map((item) => (item.id === id ? { ...item, is_read: true } : item)));
    await notificationsApi.markRead(id);
  };

  const markAllRead = async () => {
    const pending = items.filter((item) => !item.is_read);
    if (pending.length === 0) return;
    setItems((prev) => prev.map((item) => ({ ...item, is_read: true })));
    await Promise.all(pending.map((item) => notificationsApi.markRead(item.id)));
  };

  const label = (item: AdminNotification) =>
    (isArabic ? item.title_ar : item.title_en) || item.title_ar || item.title_en || "";
  const body = (item: AdminNotification) =>
    (isArabic ? item.body_ar : item.body_en) || item.body_ar || item.body_en || "";

  const relative = (iso: string) => {
    const then = new Date(iso).getTime();
    if (Number.isNaN(then)) return "";
    const minutes = Math.max(0, Math.round((Date.now() - then) / 60000));
    if (minutes < 1) return isArabic ? "الآن" : "just now";
    if (minutes < 60) return isArabic ? `قبل ${minutes} دقيقة` : `${minutes}m ago`;
    const hours = Math.round(minutes / 60);
    if (hours < 24) return isArabic ? `قبل ${hours} ساعة` : `${hours}h ago`;
    const days = Math.round(hours / 24);
    return isArabic ? `قبل ${days} يوم` : `${days}d ago`;
  };

  return (
    <div className="relative" ref={boxRef}>
      <button
        onClick={() => setOpen((value) => !value)}
        className="w-9 h-9 rounded-full bg-secondary/80 hover:bg-secondary text-foreground/70 hover:text-foreground transition-all active:scale-95 relative flex items-center justify-center"
        title={isArabic ? "الإشعارات" : "Notifications"}
        aria-label={isArabic ? "الإشعارات" : "Notifications"}
        aria-expanded={open}
      >
        <Bell className="w-4 h-4" />
        {unread > 0 && (
          <span className="absolute -top-0.5 -end-0.5 min-w-[17px] h-[17px] px-1 rounded-full bg-red-500 text-white text-[10px] font-bold flex items-center justify-center ring-2 ring-card">
            {unread > 9 ? "9+" : unread}
          </span>
        )}
      </button>

      {open && (
        <div className="absolute end-0 mt-2 w-[320px] sm:w-[360px] rounded-2xl border border-border bg-card shadow-[0_16px_48px_rgba(0,28,30,0.18)] overflow-hidden z-50">
          <div className="flex items-center justify-between px-4 py-3 border-b border-border/70">
            <div>
              <p className="text-sm font-bold text-foreground">
                {isArabic ? "الإشعارات" : "Notifications"}
              </p>
              <p className="text-[11px] text-muted-foreground">
                {unread > 0
                  ? isArabic
                    ? `${unread} غير مقروء`
                    : `${unread} unread`
                  : isArabic
                    ? "لا يوجد جديد"
                    : "Nothing new"}
              </p>
            </div>
            {unread > 0 && (
              <button
                onClick={markAllRead}
                className="flex items-center gap-1 text-[11px] font-bold text-primary hover:underline"
              >
                <CheckCheck className="w-3.5 h-3.5" />
                {isArabic ? "تحديد الكل كمقروء" : "Mark all read"}
              </button>
            )}
          </div>

          <div className="max-h-[360px] overflow-y-auto">
            {loading ? (
              <p className="px-4 py-6 text-center text-xs text-muted-foreground">
                {isArabic ? "جاري التحميل..." : "Loading..."}
              </p>
            ) : items.length === 0 ? (
              <div className="px-4 py-8 flex flex-col items-center gap-2 text-center">
                <Inbox className="w-6 h-6 text-muted-foreground" />
                <p className="text-xs text-muted-foreground">
                  {isArabic ? "لا توجد إشعارات بعد" : "No notifications yet"}
                </p>
              </div>
            ) : (
              items.map((item) => (
                <button
                  key={item.id}
                  onClick={() => !item.is_read && markRead(item.id)}
                  className={`w-full text-start px-4 py-3 border-b border-border/50 last:border-0 transition-colors hover:bg-secondary/50 ${
                    item.is_read ? "" : "bg-primary/5"
                  }`}
                >
                  <div className="flex items-start gap-2">
                    <span
                      className={`mt-1.5 w-2 h-2 rounded-full shrink-0 ${
                        item.is_read ? "bg-transparent" : "bg-primary"
                      }`}
                    />
                    <div className="min-w-0 flex-1">
                      <p className="text-[13px] font-bold text-foreground leading-snug">
                        {label(item)}
                      </p>
                      {body(item) && (
                        <p className="text-[12px] text-muted-foreground mt-0.5 leading-snug line-clamp-2">
                          {body(item)}
                        </p>
                      )}
                      <p className="text-[10px] text-muted-foreground mt-1">
                        {relative(item.created_at)}
                      </p>
                    </div>
                  </div>
                </button>
              ))
            )}
          </div>
        </div>
      )}
    </div>
  );
}
