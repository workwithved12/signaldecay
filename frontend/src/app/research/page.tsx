"use client";

import { useEffect, useState } from "react";
import { api } from "@/services/api";
import { ModelEvaluation } from "@/types";
import { EpistemicNotice, ErrorState, LoadingState } from "@/components/ui/StateBanner";

export default function ResearchPage() {
  const [evals, setEvals] = useState<ModelEvaluation[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api.getEvaluations().then(setEvals).catch((e) => setError(e.message));
  }, []);

  return (
    <div className="flex flex-col gap-5">
      <header>
        <h2 className="text-2xl font-semibold text-white tracking-tight">Research Lab</h2>
        <p className="text-sm text-slate-400 mt-0.5">Rolling-origin validation, temporal leakage prevention, and model benchmarks</p>
      </header>

      <EpistemicNotice message="Displayed benchmark metrics are computed on synthetic demo shocks to validate the evaluation pipeline. Never treat synthetic benchmarks as live real-world performance." />

      {error ? (
        <ErrorState message={error} />
      ) : evals.length === 0 ? (
        <LoadingState label="Loading evaluation experiments..." />
      ) : (
        <div className="grid grid-cols-1 gap-4">
          {evals.map((ev) => (
            <div key={ev.id} className="glass-panel rounded-2xl p-5 flex flex-col gap-4">
              <div className="flex flex-wrap items-start justify-between gap-2">
                <div>
                  <h3 className="text-sm font-semibold text-white">{ev.experiment_name}</h3>
                  <p className="text-xs text-slate-400">{ev.dataset_scope} · Validation: {ev.validation_strategy}</p>
                </div>
                <span className="text-[11px] px-2.5 py-0.5 rounded-full bg-indigo-500/20 text-indigo-200 border border-indigo-400/25">
                  {ev.model_name}
                </span>
              </div>

              <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
                {[
                  { label: "Precision", val: ev.precision },
                  { label: "Recall", val: ev.recall },
                  { label: "F1 Score", val: ev.f1_score },
                  { label: "False Alarm Rate", val: ev.false_alarm_rate },
                  { label: "Detection Delay", val: ev.detection_delay },
                  { label: "Brier Score", val: ev.brier_score },
                ].map((m) => (
                  <div key={m.label} className="rounded-xl p-3 bg-white/[0.04] border border-white/10">
                    <p className="text-[10px] text-slate-400">{m.label}</p>
                    <p className="text-base font-semibold text-white tabular-nums mt-0.5">
                      {m.val !== null && m.val !== undefined ? m.val.toFixed(3) : "N/A"}
                    </p>
                  </div>
                ))}
              </div>

              <p className="text-xs text-slate-300 border-t border-white/[0.06] pt-3">
                <strong className="text-slate-200">Assumptions:</strong> {ev.assumptions}
              </p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
