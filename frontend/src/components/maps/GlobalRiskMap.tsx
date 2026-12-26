"use client";

import { useState } from "react";
import { CountryRiskPoint } from "@/types";
import { SeverityBadge } from "@/components/ui/StateBanner";

export function GlobalRiskMap({ countries }: { countries: CountryRiskPoint[] }) {
  const [selected, setSelected] = useState<CountryRiskPoint | null>(countries[0] || null);

  const project = (lat = 0, lon = 0) => {
    const x = ((lon + 180) / 360) * 760 + 20;
    const y = ((90 - lat) / 180) * 320 + 20;
    return { x, y };
  };

  const colorFor = (score: number) =>
    score >= 75 ? "#fb7185" : score >= 55 ? "#fbbf24" : score >= 35 ? "#38bdf8" : "#34d399";

  return (
    <div className="glass-panel rounded-2xl p-5 flex flex-col gap-4">
      <div className="flex items-center justify-between">
        <div>
          <h3 className="text-sm font-semibold text-white">Global Risk Coordinate Map</h3>
          <p className="text-xs text-slate-400">Hover or click any monitored economy node</p>
        </div>
        {selected && (
          <div className="flex items-center gap-2 text-xs">
            <span className="text-white font-medium">{selected.name}</span>
            <span className="text-slate-400">Score {selected.risk_score}</span>
            <SeverityBadge severity={selected.severity} />
          </div>
        )}
      </div>

      <div className="relative w-full overflow-hidden rounded-xl bg-slate-950/50 border border-white/10">
        <svg viewBox="0 0 800 360" className="w-full h-auto block">
          {/* Subtle graticule grid */}
          {Array.from({ length: 7 }).map((_, i) => (
            <line
              key={`h-${i}`}
              x1="0"
              y1={(i + 1) * 45}
              x2="800"
              y2={(i + 1) * 45}
              stroke="rgba(255,255,255,0.06)"
              strokeDasharray="3 5"
            />
          ))}
          {Array.from({ length: 11 }).map((_, i) => (
            <line
              key={`v-${i}`}
              x1={(i + 1) * 66}
              y1="0"
              x2={(i + 1) * 66}
              y2="360"
              stroke="rgba(255,255,255,0.05)"
              strokeDasharray="3 5"
            />
          ))}

          {/* Country risk nodes */}
          {countries.map((c) => {
            const { x, y } = project(c.latitude ?? 0, c.longitude ?? 0);
            const r = Math.max(7, Math.min(18, 6 + c.risk_score / 8));
            const color = colorFor(c.risk_score);
            const isSel = selected?.iso3 === c.iso3;
            return (
              <g
                key={c.iso3}
                className="cursor-pointer"
                onMouseEnter={() => setSelected(c)}
                onClick={() => setSelected(c)}
              >
                <circle cx={x} cy={y} r={r + 8} fill={color} opacity={isSel ? 0.28 : 0.12} />
                <circle
                  cx={x}
                  cy={y}
                  r={r}
                  fill={color}
                  fillOpacity="0.82"
                  stroke={isSel ? "#ffffff" : "rgba(255,255,255,0.35)"}
                  strokeWidth={isSel ? 2 : 1}
                />
                <text
                  x={x}
                  y={y - r - 6}
                  textAnchor="middle"
                  fill="#e2e8f0"
                  fontSize="10"
                  fontWeight="500"
                >
                  {c.iso3}
                </text>
              </g>
            );
          })}
        </svg>
      </div>
    </div>
  );
}
