"""Evaluation framework with temporal leakage prevention."""

from typing import Dict, Any, List, Optional
import numpy as np


def compute_classification_metrics(
    y_true: List[int],
    y_pred: List[int],
    y_prob: Optional[List[float]] = None,
) -> Dict[str, Any]:
    yt = np.asarray(y_true, dtype=int)
    yp = np.asarray(y_pred, dtype=int)

    tp = int(np.sum((yt == 1) & (yp == 1)))
    fp = int(np.sum((yt == 0) & (yp == 1)))
    fn = int(np.sum((yt == 1) & (yp == 0)))
    tn = int(np.sum((yt == 0) & (yp == 0)))

    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0.0
    far = fp / (fp + tn) if (fp + tn) > 0 else 0.0

    brier = None
    if y_prob is not None and len(y_prob) == len(y_true) and len(y_true) > 0:
        prob = np.asarray(y_prob, dtype=float)
        brier = float(np.mean((prob - yt) ** 2))

    return {
        "precision": round(float(precision), 4),
        "recall": round(float(recall), 4),
        "f1_score": round(float(f1), 4),
        "false_alarm_rate": round(float(far), 4),
        "brier_score": round(brier, 4) if brier is not None else None,
        "counts": {"tp": tp, "fp": fp, "fn": fn, "tn": tn},
    }


def rolling_origin_split(n: int, initial_train: int = 12, step: int = 1) -> List[Dict[str, Any]]:
    """Generate non-leaking rolling-origin train/test index pairs for time-series evaluation."""
    splits = []
    for train_end in range(initial_train, n, step):
        splits.append(
            {
                "train_start": 0,
                "train_end": train_end,
                "test_index": train_end,
            }
        )
    return splits
