"use client";

import React, { useEffect, useState } from "react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  ReferenceLine,
} from "recharts";
import { MOCK_SLA_COMPLIANCE_BY_AUTHORITY } from "@/lib/mock-data";

interface SlaComplianceChartProps {
  isArabic?: boolean;
}

export function SlaComplianceChart({ isArabic = true }: SlaComplianceChartProps) {
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  if (!mounted) {
    return (
      <div className="h-[320px] w-full bg-muted/20 animate-pulse rounded-xl border border-border flex items-center justify-center">
        <span className="text-xs text-muted-foreground">جاري تحميل معدلات SLA...</span>
      </div>
    );
  }

  const data = MOCK_SLA_COMPLIANCE_BY_AUTHORITY.map((item) => ({
    name: isArabic ? item.authority_ar : item.authority_en,
    rate: item.rate,
    target: item.target,
  }));

  return (
    <div className="w-full h-[320px] text-xs">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart
          layout="vertical"
          data={data}
          margin={{ top: 10, right: 30, left: 10, bottom: 10 }}
        >
          <CartesianGrid strokeDasharray="3 3" opacity={0.3} />
          <XAxis type="number" domain={[0, 100]} unit="%" tick={{ fontSize: 11 }} />
          <YAxis
            type="category"
            dataKey="name"
            tick={{ fontSize: 11 }}
            width={isArabic ? 150 : 130}
          />
          <Tooltip
            formatter={(value: any) => [`${value}%`, isArabic ? "نسبة الالتزام" : "Compliance Rate"]}
            contentStyle={{
              backgroundColor: "hsl(var(--card))",
              borderColor: "hsl(var(--border))",
              borderRadius: "0.5rem",
              boxShadow: "0 4px 6px -1px rgba(0, 0, 0, 0.1)",
            }}
          />
          <ReferenceLine
            x={85}
            stroke="#ef4444"
            strokeDasharray="4 4"
            label={{
              value: isArabic ? "الهدف الأدنى 85%" : "Min Target 85%",
              fill: "#ef4444",
              fontSize: 10,
              position: "top",
            }}
          />
          <Bar
            dataKey="rate"
            fill="#10b981"
            radius={[0, 4, 4, 0]}
          />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
