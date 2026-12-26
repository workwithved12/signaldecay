from datetime import datetime, timezone
from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    DateTime,
    Text,
    Boolean,
    ForeignKey,
    UniqueConstraint,
    Index,
    JSON,
)
from sqlalchemy.orm import relationship
from app.database.session import Base


def utcnow():
    return datetime.now(timezone.utc)


class DataSource(Base):
    __tablename__ = "data_sources"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    display_name = Column(String(150), nullable=False)
    base_url = Column(String(500), nullable=False)
    requires_api_key = Column(Boolean, default=False)
    is_available = Column(Boolean, default=True)
    description = Column(Text, default="")
    last_fetched_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    ingestion_logs = relationship("IngestionLog", back_populates="source")


class Country(Base):
    __tablename__ = "countries"

    id = Column(Integer, primary_key=True, index=True)
    iso2 = Column(String(2), unique=True, nullable=False, index=True)
    iso3 = Column(String(3), unique=True, nullable=False, index=True)
    name = Column(String(120), nullable=False)
    region = Column(String(100), nullable=False, index=True)
    income_group = Column(String(80), default="Unknown")
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    observations = relationship("Observation", back_populates="country")
    anomalies = relationship("DetectedAnomaly", back_populates="country")
    risk_signals = relationship("RiskSignal", back_populates="country")


class Indicator(Base):
    __tablename__ = "indicators"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(80), unique=True, nullable=False, index=True)
    name = Column(String(200), nullable=False)
    category = Column(String(80), nullable=False, index=True)
    unit = Column(String(60), default="")
    frequency = Column(String(30), default="quarterly")
    source_name = Column(String(100), nullable=False)
    source_code = Column(String(120), default="")
    description = Column(Text, default="")
    higher_is_risk = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    observations = relationship("Observation", back_populates="indicator")
    anomalies = relationship("DetectedAnomaly", back_populates="indicator")
    risk_signals = relationship("RiskSignal", back_populates="indicator")


class Observation(Base):
    __tablename__ = "observations"
    __table_args__ = (
        UniqueConstraint(
            "country_id", "indicator_id", "period", name="uq_obs_country_ind_period"
        ),
        Index("ix_obs_lookup", "country_id", "indicator_id", "period"),
    )

    id = Column(Integer, primary_key=True, index=True)
    country_id = Column(Integer, ForeignKey("countries.id"), nullable=False, index=True)
    indicator_id = Column(Integer, ForeignKey("indicators.id"), nullable=False, index=True)
    period = Column(String(20), nullable=False, index=True)  # e.g. "2024-Q1", "2024-06"
    value = Column(Float, nullable=False)
    source_name = Column(String(100), nullable=False)
    is_demo_data = Column(Boolean, default=False)
    retrieved_at = Column(DateTime(timezone=True), default=utcnow)

    country = relationship("Country", back_populates="observations")
    indicator = relationship("Indicator", back_populates="observations")


class NewsArticle(Base):
    __tablename__ = "news_articles"

    id = Column(Integer, primary_key=True, index=True)
    external_id = Column(String(200), unique=True, nullable=True, index=True)
    title = Column(String(500), nullable=False)
    summary = Column(Text, default="")
    url = Column(String(1000), nullable=False)
    publisher = Column(String(150), default="Unknown")
    published_at = Column(DateTime(timezone=True), nullable=False, index=True)
    country_iso3 = Column(String(3), nullable=True, index=True)
    topic = Column(String(100), default="macroeconomics", index=True)
    event_category = Column(String(100), default="policy")
    tone_score = Column(Float, default=0.0)  # -1.0 to 1.0
    tone_label = Column(String(30), default="neutral")
    entities_json = Column(JSON, default=list)
    source_name = Column(String(100), default="gdelt")
    is_demo_data = Column(Boolean, default=False)
    retrieved_at = Column(DateTime(timezone=True), default=utcnow)


class Entity(Base):
    __tablename__ = "entities"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), unique=True, nullable=False, index=True)
    entity_type = Column(String(60), nullable=False, index=True)  # country, org, topic, indicator
    mention_count = Column(Integer, default=1)
    metadata_json = Column(JSON, default=dict)
    created_at = Column(DateTime(timezone=True), default=utcnow)


class DetectedAnomaly(Base):
    __tablename__ = "detected_anomalies"
    __table_args__ = (
        Index("ix_anom_country_period", "country_id", "period"),
    )

    id = Column(Integer, primary_key=True, index=True)
    country_id = Column(Integer, ForeignKey("countries.id"), nullable=False, index=True)
    indicator_id = Column(Integer, ForeignKey("indicators.id"), nullable=False, index=True)
    period = Column(String(20), nullable=False, index=True)
    observed_value = Column(Float, nullable=False)
    baseline_value = Column(Float, nullable=True)
    deviation_score = Column(Float, nullable=False)
    method = Column(String(80), nullable=False)  # rolling_zscore, isolation_forest, robust_mad, cusum
    severity = Column(String(30), nullable=False, index=True)  # low, moderate, high, critical
    confidence = Column(Float, nullable=False)  # 0.0 to 1.0
    epistemic_label = Column(String(50), default="statistical_anomaly")
    evidence = Column(Text, nullable=False)
    source_name = Column(String(100), default="world_bank")
    is_demo_data = Column(Boolean, default=False)
    detected_at = Column(DateTime(timezone=True), default=utcnow)

    country = relationship("Country", back_populates="anomalies")
    indicator = relationship("Indicator", back_populates="anomalies")


class RiskSignal(Base):
    __tablename__ = "risk_signals"

    id = Column(Integer, primary_key=True, index=True)
    country_id = Column(Integer, ForeignKey("countries.id"), nullable=False, index=True)
    indicator_id = Column(Integer, ForeignKey("indicators.id"), nullable=True, index=True)
    title = Column(String(250), nullable=False)
    period = Column(String(20), nullable=False, index=True)
    risk_score = Column(Float, nullable=False)  # 0 to 100
    severity = Column(String(30), nullable=False, index=True)
    detection_method = Column(String(120), nullable=False)
    confidence = Column(Float, nullable=False)
    uncertainty_note = Column(Text, default="")
    epistemic_label = Column(String(50), default="model_signal")
    evidence = Column(Text, nullable=False)
    score_breakdown_json = Column(JSON, default=dict)
    source_name = Column(String(100), default="signaldecay_engine")
    is_demo_data = Column(Boolean, default=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow)

    country = relationship("Country", back_populates="risk_signals")
    indicator = relationship("Indicator", back_populates="risk_signals")


class IngestionLog(Base):
    __tablename__ = "ingestion_logs"

    id = Column(Integer, primary_key=True, index=True)
    source_id = Column(Integer, ForeignKey("data_sources.id"), nullable=True)
    source_name = Column(String(100), nullable=False, index=True)
    status = Column(String(40), nullable=False)  # success, partial, failed, demo_seed
    records_fetched = Column(Integer, default=0)
    records_inserted = Column(Integer, default=0)
    records_skipped = Column(Integer, default=0)
    error_message = Column(Text, nullable=True)
    started_at = Column(DateTime(timezone=True), default=utcnow)
    finished_at = Column(DateTime(timezone=True), nullable=True)

    source = relationship("DataSource", back_populates="ingestion_logs")


class ModelEvaluationRecord(Base):
    __tablename__ = "model_evaluation_records"

    id = Column(Integer, primary_key=True, index=True)
    experiment_name = Column(String(200), nullable=False)
    model_name = Column(String(120), nullable=False)
    dataset_scope = Column(String(200), nullable=False)
    validation_strategy = Column(String(120), nullable=False)
    precision = Column(Float, nullable=True)
    recall = Column(Float, nullable=True)
    f1_score = Column(Float, nullable=True)
    false_alarm_rate = Column(Float, nullable=True)
    detection_delay = Column(Float, nullable=True)
    brier_score = Column(Float, nullable=True)
    sample_size = Column(Integer, default=0)
    assumptions = Column(Text, default="")
    is_demo_data = Column(Boolean, default=False)
    evaluated_at = Column(DateTime(timezone=True), default=utcnow)
