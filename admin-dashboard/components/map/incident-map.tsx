"use client";

import React from "react";
import dynamic from "next/dynamic";
import { ReportResponse, HeatmapPoint } from "@/lib/types";

interface IncidentMapProps {
  reports: ReportResponse[];
  heatmapPoints?: HeatmapPoint[];
  showHeatmap: boolean;
  onSelectReport?: (report: ReportResponse) => void;
  isArabic?: boolean;
}

const DynamicIncidentMap = dynamic(
  () => import("./incident-map-inner"),
  {
    ssr: false,
    loading: () => (
      <div className="w-full h-full min-h-[400px] bg-muted/30 animate-pulse rounded-xl border border-border flex items-center justify-center">
        <div className="text-center space-y-3">
          <div className="w-9 h-9 border-4 border-primary border-t-transparent rounded-full animate-spin mx-auto" />
          <p className="text-sm font-semibold text-muted-foreground">
            جاري تحميل خريطة بلاغات المنيا التفاعلية...
          </p>
        </div>
      </div>
    ),
  }
);

export function IncidentMap(props: IncidentMapProps) {
  return <DynamicIncidentMap {...props} />;
}
