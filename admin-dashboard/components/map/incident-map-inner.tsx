"use client";

import React from "react";
import {
  MapContainer,
  TileLayer,
  Marker,
  Popup,
  Circle,
} from "react-leaflet";
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import { ReportResponse, HeatmapPoint } from "@/lib/types";
import { CIVIC_CATEGORIES, getPhotoUrl } from "@/lib/api";

function createCategoryIcon(category: string, isEscalated: boolean) {
  const cat = CIVIC_CATEGORIES[category] || CIVIC_CATEGORIES.other;
  const pinColor = isEscalated ? "#ef4444" : cat.color;
  const pulseHtml = isEscalated
    ? `<span class="absolute -top-1 -right-1 w-3.5 h-3.5 bg-red-500 rounded-full animate-ping opacity-75"></span><span class="absolute -top-1 -right-1 w-3.5 h-3.5 bg-red-600 rounded-full"></span>`
    : "";

  return L.divIcon({
    className: "custom-incident-pin",
    html: `
      <div class="relative flex items-center justify-center w-8 h-8 rounded-full border-2 border-white shadow-md cursor-pointer hover:scale-110 transition-transform" style="background-color: ${pinColor}">
        ${pulseHtml}
        <span class="w-2.5 h-2.5 rounded-full bg-white"></span>
      </div>
    `,
    iconSize: [32, 32],
    iconAnchor: [16, 16],
    popupAnchor: [0, -16],
  });
}

interface IncidentMapInnerProps {
  reports: ReportResponse[];
  heatmapPoints?: HeatmapPoint[];
  showHeatmap: boolean;
  onSelectReport?: (report: ReportResponse) => void;
  isArabic?: boolean;
}

export default function IncidentMapInner({
  reports,
  heatmapPoints = [],
  showHeatmap,
  onSelectReport,
  isArabic = true,
}: IncidentMapInnerProps) {
  // Center of El Minya City
  const center: [number, number] = [28.109884, 30.750301];

  return (
    <div className="w-full h-full min-h-[400px] relative rounded-xl overflow-hidden border border-border shadow-xs">
      <MapContainer
        center={center}
        zoom={12}
        scrollWheelZoom={true}
        className="w-full h-full z-0"
        style={{ minHeight: "100%", width: "100%" }}
      >
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
          url={
            process.env.NEXT_PUBLIC_MAP_TILES ||
            "https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          }
        />

        {/* Heatmap overlay using weighted density circles */}
        {showHeatmap &&
          heatmapPoints.map((hp, idx) => (
            <Circle
              key={`heat-${idx}`}
              center={[hp.lat, hp.lng]}
              radius={hp.weight * 220}
              pathOptions={{
                color: "#ef4444",
                fillColor: "#ef4444",
                fillOpacity: Math.min(0.12 * hp.weight, 0.7),
                stroke: false,
              }}
            />
          ))}

        {/* Incident Pins */}
        {!showHeatmap &&
          reports.map((report) => (
            <Marker
              key={report.id}
              position={[report.lat, report.lng]}
              icon={createCategoryIcon(
                report.category,
                report.status === "escalated"
              )}
            >
              <Popup className="incident-popup">
                <div className="p-3 max-w-xs space-y-2 text-start">
                  <div className="flex items-center justify-between gap-2 border-b border-border pb-1.5">
                    <span className="font-bold text-xs text-primary">
                      {report.report_number}
                    </span>
                    <span className="text-[10px] px-1.5 py-0.5 rounded bg-muted text-muted-foreground font-medium">
                      {report.district || "المنيا"}
                    </span>
                  </div>
                  <p className="text-xs text-foreground line-clamp-2 leading-relaxed">
                    {report.description}
                  </p>
                  {report.photo_url && (
                    /* eslint-disable-next-line @next/next/no-img-element */
                    <img
                      src={getPhotoUrl(report.photo_url)}
                      alt={report.report_number}
                      className="w-full h-24 object-cover rounded-md border border-border"
                    />
                  )}
                  <div className="flex items-center justify-between pt-1 border-t border-border/50">
                    <span className="text-[11px] text-muted-foreground">
                      👍 {report.upvote_count} {isArabic ? "تأييد" : "votes"}
                    </span>
                    <button
                      type="button"
                      onClick={() => onSelectReport?.(report)}
                      className="text-xs font-semibold text-primary hover:underline cursor-pointer"
                    >
                      {isArabic ? "عرض التفاصيل ←" : "View Details →"}
                    </button>
                  </div>
                </div>
              </Popup>
            </Marker>
          ))}
      </MapContainer>
    </div>
  );
}
