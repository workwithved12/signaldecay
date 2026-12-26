"""Change-point detection algorithms including CUSUM and modular Bayesian interface."""

from typing import List, Dict, Any, Protocol
import numpy as np


def detect_cusum(
    periods: List[str],
    values: List[float],
    drift: float = 0.5,
    threshold: float = 4.0,
) -> List[Dict[str, Any]]:
    """Two-sided standardized CUSUM change-point detector."""
    if len(values) < 8:
        return []

    arr = np.asarray(values, dtype=float)
    # Baseline from initial portion to avoid look-ahead leakage
    baseline_n = max(4, len(arr) // 3)
    mu = float(np.mean(arr[:baseline_n]))
    sd = float(np.std(arr[:baseline_n], ddof=1))
    if sd <= 1e-9:
        return []

    z = (arr - mu) / sd
    pos_s = 0.0
    neg_s = 0.0
    changes = []

    for i, zi in enumerate(z):
        pos_s = max(0.0, pos_s + zi - drift)
        neg_s = min(0.0, neg_s + zi + drift)
        if pos_s > threshold:
            changes.append(
                {
                    "index": i,
                    "period": periods[i],
                    "direction": "upward",
                    "statistic": round(float(pos_s), 3),
                    "observed_value": float(arr[i]),
                    "baseline_mean": round(mu, 3),
                    "method": "cusum",
                    "confidence": round(min(0.95, 0.55 + (pos_s - threshold) * 0.08), 3),
                    "evidence": f"Upward CUSUM statistic {pos_s:.2f} exceeded threshold {threshold:.2f}.",
                }
            )
            pos_s = 0.0
        elif abs(neg_s) > threshold:
            changes.append(
                {
                    "index": i,
                    "period": periods[i],
                    "direction": "downward",
                    "statistic": round(float(abs(neg_s)), 3),
                    "observed_value": float(arr[i]),
                    "baseline_mean": round(mu, 3),
                    "method": "cusum",
                    "confidence": round(min(0.95, 0.55 + (abs(neg_s) - threshold) * 0.08), 3),
                    "evidence": f"Downward CUSUM statistic {abs(neg_s):.2f} exceeded threshold {threshold:.2f}.",
                }
            )
            neg_s = 0.0
    return changes


def detect_mean_shift_variance(
    periods: List[str],
    values: List[float],
    min_segment: int = 4,
) -> Dict[str, Any]:
    """Single-split statistical mean-shift detection minimizing pooled SSE."""
    n = len(values)
    if n < min_segment * 2:
        return {"detected": False, "reason": "Insufficient observations"}

    arr = np.asarray(values, dtype=float)
    total_sse = float(np.sum((arr - np.mean(arr)) ** 2))
    best_idx = None
    best_sse = total_sse

    for k in range(min_segment, n - min_segment + 1):
        left = arr[:k]
        right = arr[k:]
        sse = float(np.sum((left - np.mean(left)) ** 2) + np.sum((right - np.mean(right)) ** 2))
        if sse < best_sse:
            best_sse = sse
            best_idx = k

    if best_idx is None or total_sse <= 1e-9:
        return {"detected": False, "reason": "No variance reduction found"}

    r_squared = 1.0 - (best_sse / total_sse)
    return {
        "detected": r_squared >= 0.25,
        "period": periods[best_idx],
        "index": best_idx,
        "left_mean": round(float(np.mean(arr[:best_idx])), 3),
        "right_mean": round(float(np.mean(arr[best_idx:])), 3),
        "variance_explained": round(float(r_squared), 3),
        "method": "mean_shift_sse",
    }


class BayesianChangePointInterface(Protocol):
    """Modular interface for future full Bayesian Online Change-Point Detection (BOCPD)."""

    def posterior_probabilities(self, values: List[float]) -> List[float]:
        ...


class PlaceholderBayesianCPD:
    """Lightweight placeholder returning heuristic posterior shift weights until BOCPD is configured."""

    def posterior_probabilities(self, values: List[float]) -> List[float]:
        if len(values) < 4:
            return [0.0] * len(values)
        arr = np.asarray(values, dtype=float)
        diffs = np.abs(np.diff(arr, prepend=arr[0]))
        max_d = float(np.max(diffs))
        if max_d <= 1e-9:
            return [0.0] * len(arr)
        probs = np.clip(diffs / (max_d * 1.25), 0.0, 0.95)
        return [round(float(p), 3) for p in probs]
