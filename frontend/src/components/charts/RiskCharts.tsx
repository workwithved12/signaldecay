"use client";

import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

const SEVERITY_COLORS: Record<string, string> = {
  critical: "#f43f5e",
  high: "#f59e0b",
  moderate: "#38bdf8",
  low: "#10b981",
};

export function AnomalyDistributionChart({
  data,
}: {
  data: Array<{ name: string; count: number; color?: string }>;
}) {
  if (!data.length) {
    return (
      <div className="glass-panel rounded-2xl p-5 text-xs text-slate-400">
        No anomaly distribution data available.
      </div>
    );
  }

  return (
    <div className="glass-panel rounded-2xl p-5 flex flex-col gap-3">
      <div>
        <h3 className="font-display text-sm font-semibold text-white">Anomaly Distribution</h3>
        <p className="text-[11px] text-slate-400">Count by severity from live /api/v1/anomalies</p>
      </div>
      <div className="h-[210px] w-full">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data} margin={{ top: 6, right: 12, left: -12, bottom: 4 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.06)" />
            <XAxis dataKey="name" stroke="#94a3b8" fontSize={11} />
            <YAxis stroke="#64748b" fontSize={11} allowDecimals={false} />
            <Tooltip
              contentStyle={{
                backgroundColor: "rgba(15, 23, 42, 0.92)",
                borderColor: "rgba(255,255,255,0.15)",
                borderRadius: "12px",
                fontSize: "12px",
              }}
            />
            <Bar dataKey="count" radius={[6, 6, 0, 0]}>
              {data.map((entry) => (
                <Cell
                  key={entry.name}
                  fill={entry.color || SEVERITY_COLORS[entry.name.toLowerCase()] || "#38bdf8"}
                />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}

export function RegionalRiskChart({
  data,
}: {
  data: Array<{ region: string; avgRisk: number }>;
}) {
  if (!data.length) {
    return (
      <div className="glass-panel rounded-2xl p-5 text-xs text-slate-400">
        No regional risk data available.
      </div>
    );
  }

  return (
    <div className="glass-panel rounded-2xl p-5 flex flex-col gap-3">
      <div>
        <h3 className="font-display text-sm font-semibold text-white">Regional Risk Comparison</h3>
        <p className="text-[11px] text-slate-400">Average risk score by region from /api/v1/overview</p>
      </div>
      <div className="h-[220px] w-full">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data} layout="vertical" margin={{ top: 4, right: 16, left: 20, bottom: 4 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.06)" />
            <XAxis type="number" domain={[0, 100]} stroke="#64748b" fontSize={11} />
            <YAxis type="category" dataKey="region" stroke="#94a3b8" fontSize={11} width={110} />
            <Tooltip
              contentStyle={{
                backgroundColor: "rgba(15, 23, 42, 0.92)",
                borderColor: "rgba(255,255,255,0.15)",
                borderRadius: "12px",
                fontSize: "12px",
              }}
            />
            <Bar dataKey="avgRisk" fill="#38bdf8" radius={[0, 6, 6, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
