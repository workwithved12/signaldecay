"use client";

import { useEffect, useMemo, useState } from "react";
import { motion } from "framer-motion";
import { Activity, AlertTriangle, Globe, Newspaper, ShieldAlert, TrendingUp } from "lucide-react";
import {
  Bar,
  BarChart,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { api } from "@/services/api";
import { OverviewSummary } from "@/types";
import { EpistemicNotice, ErrorState, LoadingState, SeverityBadge } from "@/components/ui/StateBanner";
import { GlobalRiskMap } from "@/components/maps/GlobalRiskMap";

const SEVERITY_COLORS: Record<string, string> = {
  critical: "#f43f5e",
  high: "#f59e0b",
  moderate: "#38bdf8",
  low: "#10b981",
};

export default function OverviewPage() {
  const [data, setData] = useState<OverviewSummary | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api.getOverview().then(setData).catch((e) => setError(e.message));
  }, []);

  const severityBreakdown = useMemo(() => {
    if (!data) return [];
    const counts: Record<string, number> = { critical: 0, high: 0, moderate: 0, low: 0 };
    for (const s of data.recent_signals) {
      const k = s.severity.toLowerCase();
      counts[k] = (counts[k] || 0) + 1;
    }
    return Object.entries(counts)
      .filter(([, v]) => v > 0)
      .map(([name, value]) => ({ name, value, color: SEVERITY_COLORS[name] || "#94a3b8" }));
  }, [data]);

  if (error) {
    return (
      <div className="flex flex-col gap-5">
        <header>
          <h2 className="font-display text-3xl font-semibold text-white tracking-tight">
            Global Intelligence Overview
          </h2>
          <p className="text-sm text-slate-400 mt-1">Socioeconomic early warning monitor</p>
        </header>
        <ErrorState
          message={`${error}. Start the FastAPI backend on http://127.0.0.1:8001 to view live intelligence.`}
        />
      </div>
    );
  }

  if (!data) return <LoadingState label="Aggregating global early warning signals..." />;

  const kpis = [
    { label: "Global Risk Index", value: `${data.global_risk_index}`, icon: ShieldAlert, accent: "text-amber-300" },
    { label: "Active Signals", value: `${data.active_signals_count}`, icon: Activity, accent: "text-sky-300" },
    { label: "High/Critical", value: `${data.high_severity_anomalies}`, icon: AlertTriangle, accent: "text-rose-300" },
    { label: "Countries", value: `${data.countries_monitored}`, icon: Globe, accent: "text-emerald-300" },
    { label: "Indicators", value: `${data.indicators_tracked}`, icon: TrendingUp, accent: "text-indigo-300" },
  ];

  const gaugePct = Math.min(100, Math.max(0, data.global_risk_index));
  const gaugeDash = 251.2;
  const gaugeOffset = gaugeDash - (gaugeDash * gaugePct) / 100;

  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.35 }}
      className="flex flex-col gap-6"
    >
      <section className="glass-panel rounded-3xl px-6 py-9 sm:py-11 flex flex-col items-center text-center gap-4">
        <span className="glass-pill px-4 py-1.5 rounded-full font-mono text-[11px] uppercase tracking-[0.16em] text-sky-200">
          Early Warning Intelligence · {data.data_mode.replace("_", " ")}
        </span>
        <h2 className="font-display text-4xl sm:text-5xl md:text-6xl font-semibold text-white tracking-tight leading-[1.08] max-w-3xl">
          Signal in a Constantly Shifting World
        </h2>
        <p className="text-sm sm:text-base text-slate-300/85 max-w-2xl leading-relaxed">
          Multi-indicator socioeconomic anomaly detection, structural change-point monitoring, and
          cross-country risk intelligence.
        </p>

        <div className="w-full max-w-4xl mt-3 pt-5 border-t border-white/10 grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-4">
          {kpis.map(({ label, value, icon: Icon, accent }) => (
            <div key={label} className="flex flex-col items-center gap-1 px-2">
              <div className="flex items-center gap-1.5 text-[11px] text-slate-400">
                <Icon className={`w-3.5 h-3.5 ${accent}`} />
                <span>{label}</span>
              </div>
              <span className="font-mono text-2xl font-semibold text-white tabular-nums">{value}</span>
            </div>
          ))}
        </div>
      </section>

      <EpistemicNotice message={data.epistemic_notice} />

      <section className="grid grid-cols-1 lg:grid-cols-12 gap-5">
        <div className="glass-panel rounded-2xl p-5 lg:col-span-4 flex flex-col items-center justify-center gap-3">
          <h3 className="font-display text-sm font-semibold text-white self-start">
            Global Risk Index Gauge
          </h3>
          <div className="relative w-44 h-44 flex items-center justify-center">
            <svg className="w-full h-full -rotate-90" viewBox="0 0 100 100">
              <circle cx="50" cy="50" r="40" stroke="rgba(255,255,255,0.1)" strokeWidth="8" fill="none" />
              <circle
                cx="50"
                cy="50"
                r="40"
                stroke="#f59e0b"
                strokeWidth="8"
                strokeLinecap="round"
                fill="none"
                strokeDasharray={gaugeDash}
                strokeDashoffset={gaugeOffset}
              />
            </svg>
            <div className="absolute inset-0 flex flex-col items-center justify-center">
              <span className="font-mono text-3xl font-semibold text-white tabular-nums">
                {data.global_risk_index}
              </span>
              <span className="font-mono text-[10px] uppercase tracking-widest text-slate-400">
                / 100
              </span>
            </div>
          </div>
          <p className="text-xs text-slate-400 text-center">
            Composite score across {data.active_signals_count} active signals
          </p>
        </div>

        <div className="glass-panel rounded-2xl p-5 lg:col-span-5 flex flex-col gap-3">
          <h3 className="font-display text-sm font-semibold text-white">
            Country Risk Comparison
          </h3>
          <div className="h-[220px] w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={data.country_risk_map.slice(0, 7)}
                layout="vertical"
                margin={{ top: 4, right: 16, left: 10, bottom: 4 }}
              >
                <XAxis type="number" domain={[0, 100]} stroke="#64748b" fontSize={11} />
                <YAxis type="category" dataKey="iso3" stroke="#94a3b8" fontSize={11} width={42} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: "rgba(15, 23, 42, 0.92)",
                    borderColor: "rgba(255,255,255,0.15)",
                    borderRadius: "12px",
                    fontSize: "12px",
                  }}
                />
                <Bar dataKey="risk_score" radius={[0, 6, 6, 0]}>
                  {data.country_risk_map.slice(0, 7).map((entry) => (
                    <Cell
                      key={entry.iso3}
                      fill={SEVERITY_COLORS[entry.severity.toLowerCase()] || "#38bdf8"}
                    />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="glass-panel rounded-2xl p-5 lg:col-span-3 flex flex-col gap-3">
          <h3 className="font-display text-sm font-semibold text-white">Signal Severity</h3>
          <div className="h-[180px] w-full">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={severityBreakdown}
                  dataKey="value"
                  nameKey="name"
                  innerRadius={42}
                  outerRadius={68}
                  paddingAngle={3}
                >
                  {severityBreakdown.map((entry) => (
                    <Cell key={entry.name} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip
                  contentStyle={{
                    backgroundColor: "rgba(15, 23, 42, 0.92)",
                    borderColor: "rgba(255,255,255,0.15)",
                    borderRadius: "12px",
                    fontSize: "12px",
                  }}
                />
              </PieChart>
            </ResponsiveContainer>
          </div>
          <div className="flex flex-wrap justify-center gap-2 text-[11px] font-mono text-slate-300">
            {severityBreakdown.map((s) => (
              <span key={s.name} className="flex items-center gap-1">
                <span className="w-2 h-2 rounded-full" style={{ backgroundColor: s.color }} />
                {s.name}: {s.value}
              </span>
            ))}
          </div>
        </div>
      </section>

      <GlobalRiskMap countries={data.country_risk_map} />

      <section className="glass-panel rounded-2xl p-5 flex flex-col gap-3">
        <h3 className="font-display text-sm font-semibold text-white">Recent Economic Signals</h3>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="text-[11px] font-mono uppercase text-slate-400 border-b border-white/10">
              <tr>
                <th className="py-2 pr-3">Country</th>
                <th className="py-2 pr-3">Signal</th>
                <th className="py-2 pr-3">Period</th>
                <th className="py-2 pr-3">Score</th>
                <th className="py-2">Severity</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-white/5">
              {data.recent_signals.map((sig) => (
                <tr key={sig.id} className="hover:bg-white/[0.03] transition-colors">
                  <td className="py-2.5 pr-3 font-medium text-white">{sig.country_name || sig.country_iso3}</td>
                  <td className="py-2.5 pr-3 text-slate-300">{sig.title}</td>
                  <td className="py-2.5 pr-3 font-mono text-slate-400">{sig.period}</td>
                  <td className="py-2.5 pr-3 font-mono text-white tabular-nums">{sig.risk_score}</td>
                  <td className="py-2.5"><SeverityBadge severity={sig.severity} /></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="glass-panel rounded-2xl p-5 flex flex-col gap-3">
        <div className="flex items-center gap-2">
          <Newspaper className="w-4 h-4 text-sky-300" />
          <h3 className="font-display text-sm font-semibold text-white">News Intelligence</h3>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
          {data.latest_news.map((n) => (
            <a
              key={n.id}
              href={n.url}
              target="_blank"
              rel="noreferrer"
              className="rounded-xl p-3.5 bg-white/[0.04] border border-white/10 hover:border-white/25 transition-colors flex flex-col gap-1.5"
            >
              <span className="font-mono text-[10px] uppercase text-sky-300">{n.publisher} · {n.topic}</span>
              <p className="text-xs font-medium text-white line-clamp-2">{n.title}</p>
              <p className="text-[11px] text-slate-400 line-clamp-2">{n.summary}</p>
            </a>
          ))}
        </div>
      </section>
    </motion.div>
  );
}
