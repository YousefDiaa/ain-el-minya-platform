"use client";

import React, { useEffect, useState } from "react";
import {
  PieChart,
  Pie,
  Cell,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";
import { MOCK_STATUS_DISTRIBUTION } from "@/lib/mock-data";

interface StatusPieChartProps {
  isArabic?: boolean;
}

export function StatusPieChart({ isArabic = true }: StatusPieChartProps) {
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  if (!mounted) {
    return (
      <div className="h-[320px] w-full bg-muted/20 animate-pulse rounded-xl border border-border flex items-center justify-center">
        <span className="text-xs text-muted-foreground">جاري تحميل التوزيع...</span>
      </div>
    );
  }

  const data = MOCK_STATUS_DISTRIBUTION.map((item) => ({
    name: isArabic ? item.name_ar : item.name_en,
    value: item.value,
    color: item.color,
  }));

  return (
    <div className="w-full h-[320px] text-xs">
      <ResponsiveContainer width="100%" height="100%">
        <PieChart>
          <Pie
            data={data}
            cx="50%"
            cy="50%"
            innerRadius={60}
            outerRadius={90}
            paddingAngle={4}
            dataKey="value"
          >
            {data.map((entry, index) => (
              <Cell key={`cell-${index}`} fill={entry.color} />
            ))}
          </Pie>
          <Tooltip
            formatter={(value: any) => [`${value} بلاغ`, isArabic ? "العدد" : "Count"]}
            contentStyle={{
              backgroundColor: "hsl(var(--card))",
              borderColor: "hsl(var(--border))",
              borderRadius: "0.5rem",
              boxShadow: "0 4px 6px -1px rgba(0, 0, 0, 0.1)",
            }}
          />
          <Legend
            verticalAlign="bottom"
            height={36}
            iconType="circle"
          />
        </PieChart>
      </ResponsiveContainer>
    </div>
  );
}
