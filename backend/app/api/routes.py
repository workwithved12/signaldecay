from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.database.session import get_db
from app.models.models import (
    Country,
    Indicator,
    Observation,
    DetectedAnomaly,
    RiskSignal,
    NewsArticle,
    ModelEvaluationRecord,
    IngestionLog,
    DataSource,
)
from app.schemas.schemas import (
    CountryOut,
    IndicatorOut,
    ObservationOut,
    AnomalyOut,
    RiskSignalOut,
    NewsArticleOut,
    ModelEvaluationOut,
    IngestionLogOut,
    DataSourceOut,
    OverviewSummaryOut,
)
from app.intelligence.scoring import compute_global_risk_index
from app.analytics.changepoint import detect_cusum, detect_mean_shift_variance, PlaceholderBayesianCPD
from app.analytics.network import build_association_graph

router = APIRouter(prefix="/api/v1")


@router.get("/health")
def health_check(db: Session = Depends(get_db)):
    try:
        db.query(Country).count()
        db_ok = True
    except Exception:
        db_ok = False
    return {
        "status": "ok" if db_ok else "degraded",
        "service": "SignalDecay API",
        "database_connected": db_ok,
    }


def _enrich_anomaly(a: DetectedAnomaly) -> AnomalyOut:
    return AnomalyOut(
        id=a.id,
        country_id=a.country_id,
        indicator_id=a.indicator_id,
        country_iso3=a.country.iso3 if a.country else None,
        country_name=a.country.name if a.country else None,
        indicator_code=a.indicator.code if a.indicator else None,
        indicator_name=a.indicator.name if a.indicator else None,
        period=a.period,
        observed_value=a.observed_value,
        baseline_value=a.baseline_value,
        deviation_score=a.deviation_score,
        method=a.method,
        severity=a.severity,
        confidence=a.confidence,
        epistemic_label=a.epistemic_label,
        evidence=a.evidence,
        source_name=a.source_name,
        is_demo_data=a.is_demo_data,
        detected_at=a.detected_at,
    )


def _enrich_signal(s: RiskSignal) -> RiskSignalOut:
    return RiskSignalOut(
        id=s.id,
        country_id=s.country_id,
        indicator_id=s.indicator_id,
        country_iso3=s.country.iso3 if s.country else None,
        country_name=s.country.name if s.country else None,
        indicator_name=s.indicator.name if s.indicator else None,
        title=s.title,
        period=s.period,
        risk_score=s.risk_score,
        severity=s.severity,
        detection_method=s.detection_method,
        confidence=s.confidence,
        uncertainty_note=s.uncertainty_note,
        epistemic_label=s.epistemic_label,
        evidence=s.evidence,
        score_breakdown_json=s.score_breakdown_json or {},
        source_name=s.source_name,
        is_demo_data=s.is_demo_data,
        updated_at=s.updated_at,
    )


@router.get("/overview", response_model=OverviewSummaryOut)
def get_overview(db: Session = Depends(get_db)):
    countries = db.query(Country).all()
    indicators = db.query(Indicator).all()
    signals = db.query(RiskSignal).order_by(desc(RiskSignal.risk_score)).all()
    anomalies = db.query(DetectedAnomaly).order_by(desc(DetectedAnomaly.detected_at)).limit(10).all()
    news = db.query(NewsArticle).order_by(desc(NewsArticle.published_at)).limit(6).all()
    activity = db.query(IngestionLog).order_by(desc(IngestionLog.started_at)).limit(8).all()

    scores_by_country = {}
    for s in signals:
        scores_by_country.setdefault(s.country_id, []).append(s.risk_score)

    country_map = []
    for c in countries:
        c_scores = scores_by_country.get(c.id, [])
        avg_risk = round(sum(c_scores) / len(c_scores), 1) if c_scores else 18.0
        country_map.append(
            {
                "iso3": c.iso3,
                "iso2": c.iso2,
                "name": c.name,
                "region": c.region,
                "latitude": c.latitude,
                "longitude": c.longitude,
                "risk_score": avg_risk,
                "signal_count": len(c_scores),
                "severity": "critical" if avg_risk >= 75 else "high" if avg_risk >= 55 else "moderate" if avg_risk >= 35 else "low",
            }
        )

    high_sev = db.query(DetectedAnomaly).filter(DetectedAnomaly.severity.in_(["high", "critical"])).count()
    global_idx = compute_global_risk_index([s.risk_score for s in signals])
    has_demo = any(s.is_demo_data for s in signals) or db.query(Observation).filter_by(is_demo_data=True).count() > 0

    return OverviewSummaryOut(
        global_risk_index=global_idx,
        active_signals_count=len(signals),
        high_severity_anomalies=high_sev,
        countries_monitored=len(countries),
        indicators_tracked=len(indicators),
        data_mode="demo_seeded" if has_demo else "live",
        epistemic_notice=(
            "Currently displaying explicitly labelled synthetic demo observations processed through "
            "live statistical detectors. Relationships represent statistical associations, never proven causation."
        ),
        country_risk_map=sorted(country_map, key=lambda x: x["risk_score"], reverse=True),
        recent_anomalies=[_enrich_anomaly(a) for a in anomalies],
        recent_signals=[_enrich_signal(s) for s in signals[:8]],
        latest_news=[NewsArticleOut.model_validate(n) for n in news],
        recent_activity=[IngestionLogOut.model_validate(l) for l in activity],
    )


@router.get("/countries", response_model=List[CountryOut])
def list_countries(region: Optional[str] = None, db: Session = Depends(get_db)):
    q = db.query(Country)
    if region:
        q = q.filter(Country.region == region)
    return q.order_by(Country.name).all()


@router.get("/indicators", response_model=List[IndicatorOut])
def list_indicators(category: Optional[str] = None, db: Session = Depends(get_db)):
    q = db.query(Indicator)
    if category:
        q = q.filter(Indicator.category == category)
    return q.order_by(Indicator.category, Indicator.name).all()


@router.get("/observations", response_model=List[ObservationOut])
def list_observations(
    country_iso3: Optional[str] = None,
    indicator_code: Optional[str] = None,
    limit: int = Query(500, ge=1, le=2000),
    db: Session = Depends(get_db),
):
    q = db.query(Observation)
    if country_iso3:
        c = db.query(Country).filter_by(iso3=country_iso3.upper()).first()
        if not c:
            raise HTTPException(status_code=404, detail="Country not found")
        q = q.filter(Observation.country_id == c.id)
    if indicator_code:
        ind = db.query(Indicator).filter_by(code=indicator_code.upper()).first()
        if not ind:
            raise HTTPException(status_code=404, detail="Indicator not found")
        q = q.filter(Observation.indicator_id == ind.id)
    return q.order_by(Observation.period).limit(limit).all()


@router.get("/anomalies", response_model=List[AnomalyOut])
def list_anomalies(
    country_iso3: Optional[str] = None,
    indicator_code: Optional[str] = None,
    severity: Optional[str] = None,
    method: Optional[str] = None,
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    q = db.query(DetectedAnomaly)
    if country_iso3:
        c = db.query(Country).filter_by(iso3=country_iso3.upper()).first()
        if c:
            q = q.filter(DetectedAnomaly.country_id == c.id)
    if indicator_code:
        ind = db.query(Indicator).filter_by(code=indicator_code.upper()).first()
        if ind:
            q = q.filter(DetectedAnomaly.indicator_id == ind.id)
    if severity:
        q = q.filter(DetectedAnomaly.severity == severity.lower())
    if method:
        q = q.filter(DetectedAnomaly.method == method.lower())
    rows = q.order_by(desc(DetectedAnomaly.period), desc(DetectedAnomaly.confidence)).limit(limit).all()
    return [_enrich_anomaly(a) for a in rows]


@router.get("/signals", response_model=List[RiskSignalOut])
def list_signals(
    country_iso3: Optional[str] = None,
    severity: Optional[str] = None,
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    q = db.query(RiskSignal)
    if country_iso3:
        c = db.query(Country).filter_by(iso3=country_iso3.upper()).first()
        if c:
            q = q.filter(RiskSignal.country_id == c.id)
    if severity:
        q = q.filter(RiskSignal.severity == severity.lower())
    rows = q.order_by(desc(RiskSignal.risk_score)).limit(limit).all()
    return [_enrich_signal(s) for s in rows]


@router.get("/news", response_model=List[NewsArticleOut])
def list_news(
    topic: Optional[str] = None,
    country_iso3: Optional[str] = None,
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    q = db.query(NewsArticle)
    if topic:
        q = q.filter(NewsArticle.topic == topic)
    if country_iso3:
        q = q.filter(NewsArticle.country_iso3 == country_iso3.upper())
    return q.order_by(desc(NewsArticle.published_at)).limit(limit).all()


@router.get("/evaluation", response_model=List[ModelEvaluationOut])
def list_evaluations(db: Session = Depends(get_db)):
    return db.query(ModelEvaluationRecord).order_by(desc(ModelEvaluationRecord.evaluated_at)).all()


@router.get("/ingestion/status")
def ingestion_status(db: Session = Depends(get_db)):
    sources = db.query(DataSource).all()
    logs = db.query(IngestionLog).order_by(desc(IngestionLog.started_at)).limit(20).all()
    return {
        "sources": [DataSourceOut.model_validate(s) for s in sources],
        "recent_logs": [IngestionLogOut.model_validate(l) for l in logs],
    }


@router.get("/analytics/changepoints")
def analyze_changepoints(
    country_iso3: str = Query(...),
    indicator_code: str = Query(...),
    db: Session = Depends(get_db),
):
    c = db.query(Country).filter_by(iso3=country_iso3.upper()).first()
    ind = db.query(Indicator).filter_by(code=indicator_code.upper()).first()
    if not c or not ind:
        raise HTTPException(status_code=404, detail="Country or indicator not found")

    obs = (
        db.query(Observation)
        .filter_by(country_id=c.id, indicator_id=ind.id)
        .order_by(Observation.period)
        .all()
    )
    periods = [o.period for o in obs]
    values = [o.value for o in obs]
    cusum = detect_cusum(periods, values)
    mean_shift = detect_mean_shift_variance(periods, values)
    bayesian = PlaceholderBayesianCPD().posterior_probabilities(values)
    return {
        "country": c.iso3,
        "indicator": ind.code,
        "periods": periods,
        "values": values,
        "cusum_changepoints": cusum,
        "mean_shift": mean_shift,
        "bayesian_placeholder_probs": bayesian,
        "note": "Bayesian probabilities are from a lightweight placeholder interface until full BOCPD is configured.",
    }


@router.get("/analytics/network")
def get_network_graph(db: Session = Depends(get_db)):
    signals = db.query(RiskSignal).all()
    news = db.query(NewsArticle).all()
    sig_dicts = [
        {
            "country_iso3": s.country.iso3 if s.country else "UNK",
            "country_name": s.country.name if s.country else "Unknown",
            "indicator_code": s.indicator.code if s.indicator else "UNK",
            "indicator_name": s.indicator.name if s.indicator else "Unknown",
            "risk_score": s.risk_score,
        }
        for s in signals
    ]
    news_dicts = [
        {"country_iso3": n.country_iso3, "topic": n.topic}
        for n in news
    ]
    return build_association_graph(sig_dicts, news_dicts)
