"use client";

import { useEffect, useState } from "react";
import { api } from "@/services/api";
import { Country, RiskSignal } from "@/types";
import { ErrorState, LoadingState, SeverityBadge } from "@/components/ui/StateBanner";

export default function RegionalPage() {
  const [countries, setCountries] = useState<Country[]>([]);
  const [selected, setSelected] = useState("ARG");
  const [signals, setSignals] = useState<RiskSignal[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api.getCountries().then(setCountries).catch((e) => setError(e.message));
  }, []);

  useEffect(() => {
    api.getSignals(selected).then(setSignals).catch((e) => setError(e.message));
  }, [selected]);

  const activeCountry = countries.find((c) => c.iso3 === selected);

  return (
    <div className="flex flex-col gap-5">
      <header className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-2xl font-semibold text-white tracking-tight">Regional Intelligence</h2>
          <p className="text-sm text-slate-400 mt-0.5">Country-level early warning signals and evidence breakdowns</p>
        </div>
        <select
          value={selected}
          onChange={(e) => setSelected(e.target.value)}
          className="glass-panel rounded-xl px-3 py-2 text-xs text-white bg-slate-900/60"
        >
          {countries.map((c) => (
            <option key={c.iso3} value={c.iso3}>{c.name} ({c.region})</option>
          ))}
        </select>
      </header>

      {error ? (
        <ErrorState message={error} />
      ) : !activeCountry ? (
        <LoadingState label="Loading country profile..." />
      ) : (
        <div className="flex flex-col gap-4">
          <div className="glass-panel rounded-2xl p-5 flex flex-wrap items-center justify-between gap-4">
            <div>
              <h3 className="text-lg font-semibold text-white">{activeCountry.name}</h3>
              <p className="text-xs text-slate-400">{activeCountry.region} · {activeCountry.income_group}</p>
            </div>
            <span className="text-xs text-sky-200 bg-sky-500/15 border border-sky-400/25 px-3 py-1 rounded-full">
              {signals.length} active signals
            </span>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
            {signals.map((s) => (
              <div key={s.id} className="glass-panel rounded-2xl p-5 flex flex-col gap-3">
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <p className="text-sm font-semibold text-white">{s.title}</p>
                    <p className="text-[11px] text-slate-400">{s.period} · {s.detection_method}</p>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="text-sm font-bold text-white tabular-nums">{s.risk_score}</span>
                    <SeverityBadge severity={s.severity} />
                  </div>
                </div>
                <p className="text-xs text-slate-300 leading-relaxed">{s.evidence}</p>
                <div className="grid grid-cols-2 gap-2 pt-2 border-t border-white/[0.06] text-[11px]">
                  {Object.entries(s.score_breakdown_json || {}).map(([k, v]) => (
                    <div key={k} className="flex justify-between text-slate-400">
                      <span>{k.replace(/_/g, " ")}</span>
                      <span className="text-slate-200 tabular-nums">{v}</span>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
