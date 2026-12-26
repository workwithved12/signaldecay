"use client";

import { useEffect, useState } from "react";
import { api } from "@/services/api";
import { Anomaly } from "@/types";
import { EpistemicNotice, ErrorState, LoadingState, SeverityBadge } from "@/components/ui/StateBanner";

export default function SignalsPage() {
  const [anomalies, setAnomalies] = useState<Anomaly[]>([]);
  const [severity, setSeverity] = useState("");
  const [method, setMethod] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setLoading(true);
    api
      .getAnomalies(severity || undefined, method || undefined)
      .then(setAnomalies)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, [severity, method]);

  return (
    <div className="flex flex-col gap-5">
      <header className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-2xl font-semibold text-white tracking-tight">Global Signals & Anomalies</h2>
          <p className="text-sm text-slate-400 mt-0.5">Rolling Z-score, robust MAD, and Isolation Forest detections</p>
        </div>
        <div className="flex items-center gap-2">
          <select
            value={severity}
            onChange={(e) => setSeverity(e.target.value)}
            className="glass-panel rounded-xl px-3 py-2 text-xs text-white bg-slate-900/60 focus:outline-none"
          >
            <option value="">All Severities</option>
            <option value="critical">Critical</option>
            <option value="high">High</option>
            <option value="moderate">Moderate</option>
            <option value="low">Low</option>
          </select>
          <select
            value={method}
            onChange={(e) => setMethod(e.target.value)}
            className="glass-panel rounded-xl px-3 py-2 text-xs text-white bg-slate-900/60 focus:outline-none"
          >
            <option value="">All Methods</option>
            <option value="rolling_zscore">Rolling Z-Score</option>
            <option value="robust_mad">Robust MAD</option>
            <option value="isolation_forest">Isolation Forest</option>
          </select>
        </div>
      </header>

      <EpistemicNotice message="Every anomaly is labelled as a statistical deviation from its historical baseline, not a confirmed crisis or causal event." />

      {error ? (
        <ErrorState message={error} />
      ) : loading ? (
        <LoadingState />
      ) : (
        <div className="glass-panel rounded-2xl overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-white/[0.04] text-slate-300 border-b border-white/10">
                <tr>
                  <th className="px-4 py-3 font-medium">Country</th>
                  <th className="px-4 py-3 font-medium">Indicator</th>
                  <th className="px-4 py-3 font-medium">Period</th>
                  <th className="px-4 py-3 font-medium">Observed</th>
                  <th className="px-4 py-3 font-medium">Score</th>
                  <th className="px-4 py-3 font-medium">Method</th>
                  <th className="px-4 py-3 font-medium">Severity</th>
                  <th className="px-4 py-3 font-medium">Confidence</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-white/[0.06]">
                {anomalies.map((a) => (
                  <tr key={a.id} className="hover:bg-white/[0.04] transition-colors">
                    <td className="px-4 py-3 text-white font-medium">{a.country_name}</td>
                    <td className="px-4 py-3 text-slate-300">{a.indicator_name}</td>
                    <td className="px-4 py-3 text-slate-400">{a.period}</td>
                    <td className="px-4 py-3 text-white tabular-nums">{a.observed_value.toFixed(2)}</td>
                    <td className="px-4 py-3 text-sky-300 tabular-nums">{a.deviation_score.toFixed(2)}</td>
                    <td className="px-4 py-3 text-slate-400">{a.method}</td>
                    <td className="px-4 py-3"><SeverityBadge severity={a.severity} /></td>
                    <td className="px-4 py-3 text-slate-300 tabular-nums">{(a.confidence * 100).toFixed(0)}%</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
