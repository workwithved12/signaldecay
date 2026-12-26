from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict


class CountryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    iso2: str
    iso3: str
    name: str
    region: str
    income_group: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class IndicatorOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    code: str
    name: str
    category: str
    unit: str
    frequency: str
    source_name: str
    description: str
    higher_is_risk: bool


class ObservationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    country_id: int
    indicator_id: int
    period: str
    value: float
    source_name: str
    is_demo_data: bool
    retrieved_at: datetime


class NewsArticleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    summary: str
    url: str
    publisher: str
    published_at: datetime
    country_iso3: Optional[str] = None
    topic: str
    event_category: str
    tone_score: float
    tone_label: str
    entities_json: List[str] = []
    source_name: str
    is_demo_data: bool


class AnomalyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    country_id: int
    indicator_id: int
    country_iso3: Optional[str] = None
    country_name: Optional[str] = None
    indicator_code: Optional[str] = None
    indicator_name: Optional[str] = None
    period: str
    observed_value: float
    baseline_value: Optional[float] = None
    deviation_score: float
    method: str
    severity: str
    confidence: float
    epistemic_label: str
    evidence: str
    source_name: str
    is_demo_data: bool
    detected_at: datetime


class RiskSignalOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    country_id: int
    indicator_id: Optional[int] = None
    country_iso3: Optional[str] = None
    country_name: Optional[str] = None
    indicator_name: Optional[str] = None
    title: str
    period: str
    risk_score: float
    severity: str
    detection_method: str
    confidence: float
    uncertainty_note: str
    epistemic_label: str
    evidence: str
    score_breakdown_json: Dict[str, Any] = {}
    source_name: str
    is_demo_data: bool
    updated_at: datetime


class ModelEvaluationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    experiment_name: str
    model_name: str
    dataset_scope: str
    validation_strategy: str
    precision: Optional[float] = None
    recall: Optional[float] = None
    f1_score: Optional[float] = None
    false_alarm_rate: Optional[float] = None
    detection_delay: Optional[float] = None
    brier_score: Optional[float] = None
    sample_size: int
    assumptions: str
    is_demo_data: bool
    evaluated_at: datetime


class IngestionLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    source_name: str
    status: str
    records_fetched: int
    records_inserted: int
    records_skipped: int
    error_message: Optional[str] = None
    started_at: datetime
    finished_at: Optional[datetime] = None


class DataSourceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    display_name: str
    base_url: str
    requires_api_key: bool
    is_available: bool
    description: str
    last_fetched_at: Optional[datetime] = None


class OverviewSummaryOut(BaseModel):
    global_risk_index: float
    active_signals_count: int
    high_severity_anomalies: int
    countries_monitored: int
    indicators_tracked: int
    data_mode: str  # "demo_seeded" | "mixed" | "live"
    epistemic_notice: str
    country_risk_map: List[Dict[str, Any]]
    recent_anomalies: List[AnomalyOut]
    recent_signals: List[RiskSignalOut]
    latest_news: List[NewsArticleOut]
    recent_activity: List[IngestionLogOut]
