"use client";

import { useEffect, useState } from "react";
import { ResponsiveContainer, AreaChart, Area, XAxis, YAxis, Tooltip, CartesianGrid } from "recharts";
import { api } from "@/services/api";
import { Country, Indicator, Observation } from "@/types";
import { ErrorState, LoadingState } from "@/components/ui/StateBanner";

export default function EconomicPage() {
  const [countries, setCountries] = useState<Country[]>([]);
  const [indicators, setIndicators] = useState<Indicator[]>([]);
  const [selectedCountry, setSelectedCountry] = useState("USA");
  const [selectedIndicator, setSelectedIndicator] = useState("INFLATION_CPI");
  const [obs, setObs] = useState<Observation[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([api.getCountries(), api.getIndicators()])
      .then(([c, i]) => {
        setCountries(c);
        setIndicators(i);
      })
      .catch((e) => setError(e.message));
  }, []);

  useEffect(() => {
    api
      .getObservations(selectedCountry, selectedIndicator)
      .then(setObs)
      .catch((e) => setError(e.message));
  }, [selectedCountry, selectedIndicator]);

  const activeInd = indicators.find((i) => i.code === selectedIndicator);

  return (
    <div className="flex flex-col gap-5">
      <header className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-2xl font-semibold text-white tracking-tight">Economic Intelligence</h2>
          <p className="text-sm text-slate-400 mt-0.5">Historical macroeconomic indicator trajectories</p>
        </div>
        <div className="flex items-center gap-2">
          <select
            value={selectedCountry}
            onChange={(e) => setSelectedCountry(e.target.value)}
            className="glass-panel rounded-xl px-3 py-2 text-xs text-white bg-slate-900/60"
          >
            {countries.map((c) => (
              <option key={c.iso3} value={c.iso3}>{c.name}</option>
            ))}
          </select>
          <select
            value={selectedIndicator}
            onChange={(e) => setSelectedIndicator(e.target.value)}
            className="glass-panel rounded-xl px-3 py-2 text-xs text-white bg-slate-900/60"
          >
            {indicators.map((i) => (
              <option key={i.code} value={i.code}>{i.name}</option>
            ))}
          </select>
        </div>
      </header>

      {error ? (
        <ErrorState message={error} />
      ) : obs.length === 0 ? (
        <LoadingState label="Loading time-series observations..." />
      ) : (
        <div className="glass-panel rounded-2xl p-5 flex flex-col gap-4">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-sm font-semibold text-white">
                {activeInd?.name || selectedIndicator} — {selectedCountry}
              </h3>
              <p className="text-xs text-slate-400">{activeInd?.description} ({activeInd?.unit})</p>
            </div>
            <span className="text-[11px] text-amber-200 bg-amber-500/15 border border-amber-400/25 px-2.5 py-1 rounded-full">
              Demo series
            </span>
          </div>

          <div className="h-[340px] w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={obs}>
                <defs>
                  <linearGradient id="econGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#38bdf8" stopOpacity={0.45} />
                    <stop offset="95%" stopColor="#38bdf8" stopOpacity={0.02} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.06)" />
                <XAxis dataKey="period" stroke="#94a3b8" fontSize={11} />
                <YAxis stroke="#94a3b8" fontSize={11} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: "rgba(15, 23, 42, 0.92)",
                    borderColor: "rgba(255,255,255,0.16)",
                    borderRadius: "12px",
                    fontSize: "12px",
                  }}
                />
                <Area type="monotone" dataKey="value" stroke="#38bdf8" strokeWidth={2} fill="url(#econGrad)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}
    </div>
  );
}
