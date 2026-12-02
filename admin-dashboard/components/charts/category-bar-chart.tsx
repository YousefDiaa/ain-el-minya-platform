"use client";

import React, { useEffect, useState } from "react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";
import { MOCK_CATEGORY_COMPARISON } from "@/lib/mock-data";

interface CategoryBarChartProps {
  isArabic?: boolean;
}

export function CategoryBarChart({ isArabic = true }: CategoryBarChartProps) {
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  if (!mounted) {
    return (
      <div className="h-[320px] w-full bg-muted/20 animate-pulse rounded-xl border border-border flex items-center justify-center">
        <span className="text-xs text-muted-foreground">جاري تحميل الرسم البياني...</span>
      </div>
    );
  }

  const data = MOCK_CATEGORY_COMPARISON.map((item) => ({
    name: isArabic ? item.category_ar : item.category_en,
    current: item.current,
    previous: item.previous,
  }));

  return (
    <div className="w-full h-[320px] text-xs">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart
          data={data}
          margin={{ top: 10, right: 10, left: -20, bottom: 25 }}
        >
          <CartesianGrid strokeDasharray="3 3" opacity={0.3} />
          <XAxis
            dataKey="name"
            tick={{ fontSize: 11 }}
            interval={0}
            angle={-15}
            textAnchor="end"
          />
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
              if (value === "current")
                return isArabic ? "الشهر الحالي" : "Current Month";
              if (value === "previous")
                return isArabic ? "الشهر السابق" : "Previous Month";
              return value;
            }}
          />
          <Bar
            dataKey="current"
            fill="#0284c7"
            radius={[4, 4, 0, 0]}
            name="current"
          />
          <Bar
            dataKey="previous"
            fill="#94a3b8"
            radius={[4, 4, 0, 0]}
            name="previous"
          />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
