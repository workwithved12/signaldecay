"""Transparent, configurable early warning risk scoring engine."""

from typing import Dict, Any, List


DEFAULT_WEIGHTS = {
    "deviation_component": 0.45,
    "persistence_component": 0.25,
    "multi_indicator_component": 0.20,
    "confidence_adjustment": 0.10,
}


def compute_risk_score(
    abs_deviation: float,
    recent_anomaly_count: int = 1,
    co_moving_indicators: int = 1,
    confidence: float = 0.7,
    weights: Dict[str, float] = DEFAULT_WEIGHTS,
) -> Dict[str, Any]:
    """
    Compute a transparent 0-100 risk score with explicit component breakdown.
    """
    dev_norm = min(1.0, abs_deviation / 5.0)
    pers_norm = min(1.0, recent_anomaly_count / 4.0)
    co_norm = min(1.0, co_moving_indicators / 4.0)
    conf_norm = max(0.0, min(1.0, confidence))

    raw = (
        dev_norm * weights["deviation_component"]
        + pers_norm * weights["persistence_component"]
        + co_norm * weights["multi_indicator_component"]
        + conf_norm * weights["confidence_adjustment"]
    )
    score = round(min(100.0, max(0.0, raw * 100.0)), 1)

    if score >= 75:
        severity = "critical"
    elif score >= 55:
        severity = "high"
    elif score >= 35:
        severity = "moderate"
    else:
        severity = "low"

    return {
        "risk_score": score,
        "severity": severity,
        "breakdown": {
            "deviation_contribution": round(dev_norm * weights["deviation_component"] * 100, 1),
            "persistence_contribution": round(pers_norm * weights["persistence_component"] * 100, 1),
            "co_movement_contribution": round(co_norm * weights["multi_indicator_component"] * 100, 1),
            "confidence_contribution": round(conf_norm * weights["confidence_adjustment"] * 100, 1),
        },
        "weights": weights,
    }


def compute_global_risk_index(risk_scores: List[float]) -> float:
    if not risk_scores:
        return 0.0
    return round(float(sum(risk_scores) / len(risk_scores)), 1)
