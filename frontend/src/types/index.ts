export interface Country {
  id: number;
  iso2: string;
  iso3: string;
  name: string;
  region: string;
  income_group: string;
  latitude?: number;
  longitude?: number;
}

export interface Indicator {
  id: number;
  code: string;
  name: string;
  category: string;
  unit: string;
  frequency: string;
  source_name: string;
  description: string;
  higher_is_risk: boolean;
}

export interface Observation {
  id: number;
  country_id: number;
  indicator_id: number;
  period: string;
  value: number;
  source_name: string;
  is_demo_data: boolean;
  retrieved_at: string;
}

export interface Anomaly {
  id: number;
  country_iso3?: string;
  country_name?: string;
  indicator_code?: string;
  indicator_name?: string;
  period: string;
  observed_value: number;
  baseline_value?: number;
  deviation_score: number;
  method: string;
  severity: "low" | "moderate" | "high" | "critical" | string;
  confidence: number;
  epistemic_label: string;
  evidence: string;
  source_name: string;
  is_demo_data: boolean;
}

export interface RiskSignal {
  id: number;
  country_iso3?: string;
  country_name?: string;
  indicator_name?: string;
  title: string;
  period: string;
  risk_score: number;
  severity: string;
  detection_method: string;
  confidence: number;
  uncertainty_note: string;
  epistemic_label: string;
  evidence: string;
  score_breakdown_json: Record<string, number>;
  source_name: string;
  is_demo_data: boolean;
}

export interface NewsArticle {
  id: number;
  title: string;
  summary: string;
  url: string;
  publisher: string;
  published_at: string;
  country_iso3?: string;
  topic: string;
  event_category: string;
  tone_score: number;
  tone_label: string;
  entities_json: string[];
  source_name: string;
  is_demo_data: boolean;
}

export interface CountryRiskPoint {
  iso3: string;
  iso2: string;
  name: string;
  region: string;
  latitude?: number;
  longitude?: number;
  risk_score: number;
  signal_count: number;
  severity: string;
}

export interface IngestionLog {
  id: number;
  source_name: string;
  status: string;
  records_fetched: number;
  records_inserted: number;
  records_skipped: number;
  error_message?: string;
  started_at: string;
}

export interface OverviewSummary {
  global_risk_index: number;
  active_signals_count: number;
  high_severity_anomalies: number;
  countries_monitored: number;
  indicators_tracked: number;
  data_mode: string;
  epistemic_notice: string;
  country_risk_map: CountryRiskPoint[];
  recent_anomalies: Anomaly[];
  recent_signals: RiskSignal[];
  latest_news: NewsArticle[];
  recent_activity: IngestionLog[];
}

export interface ModelEvaluation {
  id: number;
  experiment_name: string;
  model_name: string;
  dataset_scope: string;
  validation_strategy: string;
  precision?: number;
  recall?: number;
  f1_score?: number;
  false_alarm_rate?: number;
  detection_delay?: number;
  brier_score?: number;
  sample_size: number;
  assumptions: string;
  is_demo_data: boolean;
}
