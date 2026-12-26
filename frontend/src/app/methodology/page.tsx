export default function MethodologyPage() {
  const sections = [
    {
      title: "1. Anomaly Detection Pipeline",
      body: "SignalDecay runs three complementary detectors on each indicator series: (a) Causal Rolling Z-Score with a 1-period shift so current observations never leak into their baseline; (b) Robust Modified Z-Score using Median Absolute Deviation (MAD) to resist extreme historical spikes; and (c) Isolation Forest on both level and first-difference features.",
    },
    {
      title: "2. Change-Point Detection",
      body: "Structural regime shifts are monitored via two-sided standardized CUSUM and single-split pooled SSE mean-shift detection. A modular BayesianChangePointInterface is exposed for future integration of full Bayesian Online Change-Point Detection (BOCPD).",
    },
    {
      title: "3. Early Warning Risk Scoring",
      body: "Each risk signal computes a transparent 0–100 score using documented weights: 45% deviation magnitude, 25% recent anomaly persistence, 20% multi-indicator co-movement, and 10% confidence adjustment. Every signal stores its exact score breakdown.",
    },
    {
      title: "4. Epistemic Guardrails & Causality",
      body: "The platform strictly separates observed facts, statistical anomalies, model signals, and hypotheses. NetworkX graphs and news-to-indicator overlays represent statistical associations and co-occurrences only—never proven causal relationships.",
    },
    {
      title: "5. Data Sources & Demo Mode",
      body: "Independent connectors are prepared for World Bank API, FRED API (requires FRED_API_KEY), GDELT DOC 2.0, and Our World in Data. When offline or unconfigured, SignalDecay uses explicitly labelled synthetic demo observations.",
    },
  ];

  return (
    <div className="flex flex-col gap-5">
      <header>
        <h2 className="text-2xl font-semibold text-white tracking-tight">Methodology & Limitations</h2>
        <p className="text-sm text-slate-400 mt-0.5">Algorithms, uncertainty handling, data provenance, and evaluation rules</p>
      </header>
      <div className="grid grid-cols-1 gap-4">
        {sections.map((s) => (
          <section key={s.title} className="glass-panel rounded-2xl p-5">
            <h3 className="text-sm font-semibold text-white mb-2">{s.title}</h3>
            <p className="text-xs text-slate-300 leading-relaxed">{s.body}</p>
          </section>
        ))}
      </div>
    </div>
  );
}
