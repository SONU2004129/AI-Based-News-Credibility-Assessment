"""
src/evaluation/metrics.py

All evaluation metrics for the credibility assessment system.
Every number saved here must come from actual model predictions.

Spec reference: algorithm_spec.md §10.1, §10.4
Metrics: accuracy, macro-F1, AUC-ROC, ECE, Brier score
"""
from __future__ import annotations

import numpy as np
from sklearn.metrics import (
    accuracy_score, f1_score, roc_auc_score
)

from src.utils.logging_utils import get_logger

logger = get_logger(__name__)

N_ECE_BINS = 10   # B: number of ECE bins


def compute_ece(y_true: np.ndarray, y_prob: np.ndarray, n_bins: int = N_ECE_BINS) -> float:
    """
    Expected Calibration Error (ECE).
    Partitions [0,1] into n_bins equal-width bins and computes
    weighted mean |accuracy - confidence| per bin.
    """
    bin_edges = np.linspace(0.0, 1.0, n_bins + 1)
    ece = 0.0
    n   = len(y_true)
    for lo, hi in zip(bin_edges[:-1], bin_edges[1:]):
        mask = (y_prob >= lo) & (y_prob < hi)
        if hi == 1.0:   # include right edge in last bin
            mask = (y_prob >= lo) & (y_prob <= hi)
        if mask.sum() == 0:
            continue
        bin_conf  = float(y_prob[mask].mean())
        bin_acc   = float(y_true[mask].mean())
        bin_n     = int(mask.sum())
        ece += (bin_n / n) * abs(bin_acc - bin_conf)
    return float(ece)


def compute_brier(y_true: np.ndarray, y_prob: np.ndarray) -> float:
    """Brier score = mean squared error between probabilities and labels."""
    return float(np.mean((y_prob - y_true) ** 2))


def compute_all_metrics(
    y_true: np.ndarray,
    y_hat: np.ndarray,     # raw sigmoid outputs
    y_hat_cal: np.ndarray, # temperature-scaled outputs
    threshold: float = 0.5,
    n_ece_bins: int = N_ECE_BINS,
) -> dict[str, float]:
    """
    Compute the full metric suite.

    Returns dict with:
        accuracy, macro_f1, auc_roc          (from y_hat)
        ece_raw, brier_raw                    (from y_hat, uncalibrated)
        ece_cal, brier_cal                    (from y_hat_cal, calibrated)
        n                                     (sample size)
    """
    y_pred = (y_hat >= threshold).astype(int)

    metrics: dict[str, float] = {}
    metrics["n"]         = float(len(y_true))
    metrics["accuracy"]  = float(accuracy_score(y_true, y_pred))
    metrics["macro_f1"]  = float(f1_score(y_true, y_pred, average="macro", zero_division=0))

    try:
        metrics["auc_roc"] = float(roc_auc_score(y_true, y_hat))
    except ValueError:
        # Only one class in y_true (can happen with very small test sets)
        metrics["auc_roc"] = float("nan")
        logger.warning("AUC-ROC undefined: only one class in y_true")

    metrics["ece_raw"]   = compute_ece(y_true, y_hat,     n_ece_bins)
    metrics["brier_raw"] = compute_brier(y_true, y_hat)
    metrics["ece_cal"]   = compute_ece(y_true, y_hat_cal, n_ece_bins)
    metrics["brier_cal"] = compute_brier(y_true, y_hat_cal)

    return metrics
