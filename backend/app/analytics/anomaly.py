"""Statistical and ML anomaly detection modules for time-series indicators."""

from typing import List, Dict, Any
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest


def classify_severity(abs_score: float) -> str:
    if abs_score >= 4.0:
        return "critical"
    if abs_score >= 3.0:
        return "high"
    if abs_score >= 2.5:
        return "moderate"
    return "low"


def detect_rolling_zscore(
    periods: List[str],
    values: List[float],
    window: int = 12,
    threshold: float = 2.5,
) -> List[Dict[str, Any]]:
    """Detect anomalies using a causal (backward-looking) rolling Z-score."""
    if len(values) < max(4, window // 2):
        return []

    s = pd.Series(values, dtype=float)
    min_p = max(4, window // 2)
    # Shift by 1 so the current observation never leaks into its own baseline
    rolling_mean = s.shift(1).rolling(window=window, min_periods=min_p).mean()
    rolling_std = s.shift(1).rolling(window=window, min_periods=min_p).std(ddof=1)

    results = []
    for i, val in enumerate(values):
        mu = rolling_mean.iloc[i]
        sd = rolling_std.iloc[i]
        if pd.isna(mu) or pd.isna(sd) or sd <= 1e-9:
            continue
        z = float((val - mu) / sd)
        if abs(z) >= threshold:
            conf = float(min(0.96, 0.55 + (abs(z) - threshold) * 0.12))
            results.append(
                {
                    "index": i,
                    "period": periods[i],
                    "observed_value": float(val),
                    "baseline_value": float(mu),
                    "deviation_score": round(z, 3),
                    "method": "rolling_zscore",
                    "severity": classify_severity(abs(z)),
                    "confidence": round(conf, 3),
                    "evidence": (
                        f"Value {val:.2f} deviates {z:+.2f} SD from prior "
                        f"{window}-period rolling mean {mu:.2f} (SD={sd:.2f})."
                    ),
                }
            )
    return results


def detect_robust_mad(
    periods: List[str],
    values: List[float],
    threshold: float = 3.2,
) -> List[Dict[str, Any]]:
    """Detect anomalies using Median Absolute Deviation (modified Z-score)."""
    if len(values) < 6:
        return []

    arr = np.asarray(values, dtype=float)
    median = float(np.median(arr))
    abs_dev = np.abs(arr - median)
    mad = float(np.median(abs_dev))
    if mad <= 1e-9:
        return []

    modified_z = 0.6745 * (arr - median) / mad
    results = []
    for i, z in enumerate(modified_z):
        if abs(z) >= threshold:
            conf = float(min(0.95, 0.58 + (abs(z) - threshold) * 0.1))
            results.append(
                {
                    "index": i,
                    "period": periods[i],
                    "observed_value": float(arr[i]),
                    "baseline_value": round(median, 3),
                    "deviation_score": round(float(z), 3),
                    "method": "robust_mad",
                    "severity": classify_severity(abs(float(z))),
                    "confidence": round(conf, 3),
                    "evidence": (
                        f"Modified Z-score {z:+.2f} relative to series median "
                        f"{median:.2f} (MAD={mad:.2f})."
                    ),
                }
            )
    return results


def detect_isolation_forest(
    periods: List[str],
    values: List[float],
    contamination: float = 0.08,
    random_state: int = 42,
) -> List[Dict[str, Any]]:
    """Univariate + first-difference Isolation Forest anomaly detector."""
    if len(values) < 12:
        return []

    arr = np.asarray(values, dtype=float)
    diffs = np.diff(arr, prepend=arr[0])
    features = np.column_stack([arr, diffs])

    clf = IsolationForest(
        contamination=min(max(contamination, 0.01), 0.25),
        random_state=random_state,
        n_estimators=100,
    )
    preds = clf.fit_predict(features)
    scores = clf.decision_function(features)  # lower = more anomalous

    median_val = float(np.median(arr))
    results = []
    for i, pred in enumerate(preds):
        if pred == -1:
            anom_strength = float(max(0.0, -scores[i]) * 10.0)
            sev = "high" if anom_strength >= 1.5 else "moderate"
            conf = float(min(0.90, 0.50 + anom_strength * 0.15))
            results.append(
                {
                    "index": i,
                    "period": periods[i],
                    "observed_value": float(arr[i]),
                    "baseline_value": round(median_val, 3),
                    "deviation_score": round(anom_strength, 3),
                    "method": "isolation_forest",
                    "severity": sev,
                    "confidence": round(conf, 3),
                    "evidence": (
                        f"Isolation Forest flagged (value={arr[i]:.2f}, "
                        f"step_change={diffs[i]:+.2f}) with decision score {scores[i]:.3f}."
                    ),
                }
            )
    return results
