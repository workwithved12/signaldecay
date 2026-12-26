import {
  Anomaly,
  Country,
  Indicator,
  ModelEvaluation,
  NewsArticle,
  Observation,
  OverviewSummary,
  RiskSignal,
} from "@/types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000/api/v1";

async function fetchJson<T>(path: string): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, { cache: "no-store" });
  if (!res.ok) {
    throw new Error(`API ${path} failed with status ${res.status}`);
  }
  return res.json();
}

export const api = {
  getOverview: () => fetchJson<OverviewSummary>("/overview"),
  getCountries: () => fetchJson<Country[]>("/countries"),
  getIndicators: () => fetchJson<Indicator[]>("/indicators"),
  getObservations: (country?: string, indicator?: string) => {
    const params = new URLSearchParams();
    if (country) params.set("country_iso3", country);
    if (indicator) params.set("indicator_code", indicator);
    const qs = params.toString();
    return fetchJson<Observation[]>(`/observations${qs ? `?${qs}` : ""}`);
  },
  getAnomalies: (severity?: string, method?: string) => {
    const params = new URLSearchParams();
    if (severity) params.set("severity", severity);
    if (method) params.set("method", method);
    const qs = params.toString();
    return fetchJson<Anomaly[]>(`/anomalies${qs ? `?${qs}` : ""}`);
  },
  getSignals: (country?: string) => {
    const params = new URLSearchParams();
    if (country) params.set("country_iso3", country);
    const qs = params.toString();
    return fetchJson<RiskSignal[]>(`/signals${qs ? `?${qs}` : ""}`);
  },
  getNews: (topic?: string) => {
    const params = new URLSearchParams();
    if (topic) params.set("topic", topic);
    const qs = params.toString();
    return fetchJson<NewsArticle[]>(`/news${qs ? `?${qs}` : ""}`);
  },
  getEvaluations: () => fetchJson<ModelEvaluation[]>("/evaluation"),
  getChangepoints: (country: string, indicator: string) =>
    fetchJson<{
      country: string;
      indicator: string;
      periods: string[];
      values: number[];
      cusum_changepoints: Array<{ period: string; direction: string; statistic: number; evidence: string }>;
      mean_shift: { detected: boolean; period?: string; left_mean?: number; right_mean?: number; variance_explained?: number };
    }>(`/analytics/changepoints?country_iso3=${country}&indicator_code=${indicator}`),
};
