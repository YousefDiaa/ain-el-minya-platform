"use client";

import React, { useEffect, useState } from "react";
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from "recharts";
import { MOCK_VOLUME_TREND_30_DAYS } from "@/lib/mock-data";

interface VolumeTrendChartProps {
  isArabic?: boolean;
}

export function VolumeTrendChart({ isArabic = true }: VolumeTrendChartProps) {
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  if (!mounted) {
    return (
      <div className="h-[320px] w-full bg-muted/20 animate-pulse rounded-xl border border-border flex items-center justify-center">
        <span className="text-xs text-muted-foreground">جاري تحميل المؤشرات...</span>
      </div>
    );
  }

  return (
    <div className="w-full h-[320px] text-xs">
      <ResponsiveContainer width="100%" height="100%">
        <AreaChart
          data={MOCK_VOLUME_TREND_30_DAYS}
          margin={{ top: 10, right: 10, left: -20, bottom: 0 }}
        >
          <defs>
            <linearGradient id="colorTotal" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.4} />
              <stop offset="95%" stopColor="#3b82f6" stopOpacity={0.0} />
            </linearGradient>
            <linearGradient id="colorResolved" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#10b981" stopOpacity={0.4} />
              <stop offset="95%" stopColor="#10b981" stopOpacity={0.0} />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" opacity={0.3} />
          <XAxis dataKey="date" tick={{ fontSize: 10 }} />
          <YAxis tick={{ fontSize: 11 }} />
          <Tooltip
            contentStyle={{
              backgroundColor: "hsl(var(--card))",
              borderColor: "hsl(var(--border))",
              borderRadius: "0.5rem",
              boxShadow: "0 4px 6px -1px rgba(0, 0, 0, 0.1)",
            }}
          />
          <Legend
            verticalAlign="top"
            height={36}
            formatter={(value) => {
              if (value === "total")
                return isArabic ? "إجمالي البلاغات المسجلة" : "Incoming Reports";
              if (value === "resolved")
                return isArabic ? "البلاغات المنجزة" : "Resolved Reports";
              return value;
            }}
          />
          <Area
            type="monotone"
            dataKey="total"
            stroke="#3b82f6"
            strokeWidth={2}
            fillOpacity={1}
            fill="url(#colorTotal)"
            name="total"
          />
          <Area
            type="monotone"
            dataKey="resolved"
            stroke="#10b981"
            strokeWidth={2}
            fillOpacity={1}
            fill="url(#colorResolved)"
            name="resolved"
          />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}
