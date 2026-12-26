import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.analytics.anomaly import (
    detect_rolling_zscore,
    detect_robust_mad,
    detect_isolation_forest,
)
from app.analytics.changepoint import (
    detect_cusum,
    detect_mean_shift_variance,
    PlaceholderBayesianCPD,
)
from app.analytics.nlp import process_article
from app.analytics.network import build_association_graph
from app.intelligence.scoring import compute_risk_score, compute_global_risk_index
from app.evaluation.metrics import compute_classification_metrics, rolling_origin_split


def test_rolling_zscore_detects_spike():
    periods = [f"2022-{i:02d}" for i in range(1, 21)]
    values = [2.0, 2.1, 1.9, 2.0, 2.2, 1.8, 2.1, 2.0, 1.9, 2.1, 2.0, 2.0, 2.1, 1.9, 2.0, 2.1, 2.0, 1.9, 2.0, 8.5]
    anoms = detect_rolling_zscore(periods, values, window=10, threshold=2.5)
    assert len(anoms) >= 1
    assert anoms[-1]["period"] == "2022-20"
    assert anoms[-1]["deviation_score"] > 2.5


def test_robust_mad_detects_outlier():
    periods = [f"P{i}" for i in range(12)]
    values = [10, 11, 10, 9, 10, 11, 10, 10, 9, 11, 10, 30]
    anoms = detect_robust_mad(periods, values, threshold=3.2)
    assert len(anoms) == 1
    assert anoms[0]["period"] == "P11"


def test_isolation_forest_runs():
    periods = [f"P{i}" for i in range(20)]
    values = [1.0 + (i % 2) * 0.1 for i in range(18)] + [9.0, 10.5]
    anoms = detect_isolation_forest(periods, values, contamination=0.1)
    assert len(anoms) >= 1


def test_cusum_and_mean_shift():
    periods = [f"Q{i}" for i in range(20)]
    values = [1.0, 1.2, 0.9, 1.1, 1.0, 0.8, 1.1, 1.0, 1.2, 0.9, 5.0, 5.2, 5.1, 4.9, 5.3, 5.0, 5.1, 5.2, 5.0, 5.1]
    cusum = detect_cusum(periods, values, threshold=4.0)
    assert len(cusum) >= 1
    assert cusum[0]["direction"] == "upward"

    shift = detect_mean_shift_variance(periods, values)
    assert shift["detected"] is True
    assert shift["variance_explained"] > 0.8

    bayes = PlaceholderBayesianCPD().posterior_probabilities(values)
    assert len(bayes) == len(values)


def test_nlp_pipeline():
    res = process_article(
        "Federal Reserve warns of inflation risk and rising prices",
        "Monetary policy officials watch CPI and cost of living closely.",
    )
    assert "Federal Reserve" in res["entities"]
    assert res["topic"] in ("inflation", "monetary_policy")
    assert res["tone_label"] in ("negative", "neutral", "positive")


def test_network_graph():
    g = build_association_graph(
        [{"country_iso3": "USA", "country_name": "United States", "indicator_code": "INFLATION_CPI", "indicator_name": "Inflation", "risk_score": 68}],
        [{"country_iso3": "USA", "topic": "inflation"}],
    )
    assert len(g["nodes"]) == 3
    assert len(g["edges"]) == 2
    assert "not causal" in g["disclaimer"].lower()


def test_risk_scoring_and_metrics():
    scored = compute_risk_score(abs_deviation=3.8, recent_anomaly_count=3, co_moving_indicators=2, confidence=0.82)
    assert 0 <= scored["risk_score"] <= 100
    assert "deviation_contribution" in scored["breakdown"]
    assert compute_global_risk_index([40.0, 60.0]) == 50.0

    m = compute_classification_metrics([0, 0, 1, 1], [0, 1, 1, 1], [0.1, 0.6, 0.8, 0.9])
    assert m["recall"] == 1.0
    assert m["precision"] == round(2 / 3, 4)
    assert m["brier_score"] is not None

    splits = rolling_origin_split(20, initial_train=12, step=1)
    assert len(splits) == 8
    assert splits[0]["train_end"] == 12
    assert splits[0]["test_index"] == 12
