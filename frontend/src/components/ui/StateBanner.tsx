"use client";

import { AlertTriangle, Info, Loader2 } from "lucide-react";

export function SeverityBadge({ severity }: { severity: string }) {
  const s = severity.toLowerCase();
  const styles =
    s === "critical"
      ? "bg-rose-500/20 text-rose-200 border-rose-400/30"
      : s === "high"
      ? "bg-amber-500/20 text-amber-200 border-amber-400/30"
      : s === "moderate"
      ? "bg-sky-500/20 text-sky-200 border-sky-400/30"
      : "bg-emerald-500/20 text-emerald-200 border-emerald-400/30";
  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-[11px] font-medium border ${styles}`}>
      {severity}
    </span>
  );
}

export function EpistemicNotice({ message }: { message: string }) {
  return (
    <div className="glass-panel rounded-xl px-4 py-3 flex items-start gap-3 text-xs text-slate-300 border-sky-400/20">
      <Info className="w-4 h-4 text-sky-300 shrink-0 mt-0.5" />
      <span>{message}</span>
    </div>
  );
}

export function LoadingState({ label = "Loading intelligence feed..." }: { label?: string }) {
  return (
    <div className="glass-panel rounded-2xl p-10 flex items-center justify-center gap-3 text-slate-300 text-sm">
      <Loader2 className="w-5 h-5 animate-spin text-sky-300" />
      <span>{label}</span>
    </div>
  );
}

export function ErrorState({ message }: { message: string }) {
  return (
    <div className="glass-panel rounded-2xl p-6 flex items-center gap-3 text-amber-200 text-sm border-amber-400/25">
      <AlertTriangle className="w-5 h-5 shrink-0" />
      <div>
        <p className="font-medium">Backend connection unavailable</p>
        <p className="text-xs text-slate-300 mt-0.5">{message}</p>
      </div>
    </div>
  );
}
