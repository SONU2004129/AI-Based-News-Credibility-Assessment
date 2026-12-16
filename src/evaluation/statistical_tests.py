"""
src/evaluation/statistical_tests.py

Pre-registered statistical tests T1–T6 (McNemar + Bootstrap CI).
Only the 6 pre-registered tests are run (Bonferroni corrected).

Spec reference: algorithm_spec.md §10.4
  T1: A0 vs A1   T2: A1 vs A2   T3: A2 vs A3
  T4: A2 vs A4   T5: A4 vs A4b  T6: A4b vs A5
  Bonferroni threshold: p < 0.0083
"""
from __future__ import annotations

import numpy as np
from scipy.stats import binom

from src.utils.logging_utils import get_logger

logger = get_logger(__name__)

BONFERRONI_THRESHOLD = 0.0083   # 0.05 / 6
N_BOOTSTRAP          = 10_000
RANDOM_SEED          = 42

# Pre-registered test pairs (I-3 from technical_review)
REGISTERED_TESTS = [
    ("A0", "A1",  "T1: Does multi-source evidence help over claim-only?"),
    ("A1", "A2",  "T2: Does relevance attention help over uniform aggregation?"),
    ("A2", "A3",  "T3: Does contradiction signal help over relevance-only? (H2)"),
    ("A2", "A4",  "T4: Does independence weighting help over relevance-only? (H1, primary)"),
    ("A4", "A4b", "T5: Does adding contradiction to independence-weighted system help?"),
    ("A4b","A5",  "T6: Does L_ind regularizer improve A4b?"),
]


def mcnemar_test(
    y_true: np.ndarray,
    y_pred_a: np.ndarray,
    y_pred_b: np.ndarray,
    exact_threshold: int = 25,
) -> dict:
    """
    McNemar's test comparing two systems on the same claim set.

    Uses exact binomial test if discordant pairs < exact_threshold,
    chi-squared approximation otherwise.

    Returns dict: b, c, statistic, p_value, test_type.
    """
    # Discordant pairs
    b = int(((y_pred_a == 1) & (y_pred_b == 0) & (y_true == y_true)).sum())
    c = int(((y_pred_a == 0) & (y_pred_b == 1) & (y_true == y_true)).sum())
    n_discordant = b + c

    if n_discordant == 0:
        return {"b": 0, "c": 0, "statistic": 0.0, "p_value": 1.0, "test_type": "exact"}

    if n_discordant < exact_threshold:
        # Exact binomial test: under H0, b ~ Binomial(b+c, 0.5)
        p_value = float(2 * min(
            binom.cdf(b, n_discordant, 0.5),
            binom.cdf(c, n_discordant, 0.5),
        ))
        p_value = min(p_value, 1.0)
        return {
            "b": b, "c": c,
            "statistic": float(n_discordant),
            "p_value": p_value,
            "test_type": "exact_binomial",
        }
    else:
        # Chi-squared approximation
        statistic = float((abs(b - c) - 1) ** 2 / (b + c))
        from scipy.stats import chi2
        p_value = float(1 - chi2.cdf(statistic, df=1))
        return {
            "b": b, "c": c,
            "statistic": statistic,
            "p_value": p_value,
            "test_type": "chi_squared",
        }


def cohens_h(p1: float, p2: float) -> float:
    """Cohen's h effect size for proportion difference."""
    phi1 = 2 * np.arcsin(np.sqrt(np.clip(p1, 0, 1)))
    phi2 = 2 * np.arcsin(np.sqrt(np.clip(p2, 0, 1)))
    return float(abs(phi1 - phi2))


def bootstrap_ci(
    y_true: np.ndarray,
    y_hat: np.ndarray,
    metric_fn,
    n_iter: int = N_BOOTSTRAP,
    alpha: float = 0.05,
    seed: int = RANDOM_SEED,
) -> tuple[float, float]:
    """
    Bootstrap 95% CI for any scalar metric.

    metric_fn: callable(y_true_subset, y_hat_subset) → float
    Returns (lower, upper) 95% CI bounds.
    """
    rng = np.random.default_rng(seed)
    n   = len(y_true)
    stats = []
    for _ in range(n_iter):
        idx = rng.integers(0, n, size=n)
        try:
            s = metric_fn(y_true[idx], y_hat[idx])
            if np.isfinite(s):
                stats.append(s)
        except Exception:
            pass
    if not stats:
        return float("nan"), float("nan")
    lower = float(np.percentile(stats, 100 * alpha / 2))
    upper = float(np.percentile(stats, 100 * (1 - alpha / 2)))
    return lower, upper


def run_all_tests(predictions: dict[str, dict]) -> dict:
    """
    Run all 6 pre-registered McNemar tests.

    predictions: {ablation: {'y_true': ..., 'y_pred': ..., 'y_hat': ...}}

    Returns dict of test results keyed by 'T1'–'T6'.
    """
    results = {}
    for i, (abl_a, abl_b, description) in enumerate(REGISTERED_TESTS, start=1):
        test_key = f"T{i}"
        if abl_a not in predictions or abl_b not in predictions:
            logger.warning(f"{test_key}: missing predictions for {abl_a} or {abl_b}")
            results[test_key] = {"error": "missing predictions"}
            continue

        y_true  = predictions[abl_a]["y_true"]
        y_pred_a = predictions[abl_a]["y_pred"]
        y_pred_b = predictions[abl_b]["y_pred"]
        acc_a = float(np.mean(y_pred_a == y_true))
        acc_b = float(np.mean(y_pred_b == y_true))

        mc = mcnemar_test(y_true, y_pred_a, y_pred_b)
        h  = cohens_h(acc_a, acc_b)
        significant = mc["p_value"] < BONFERRONI_THRESHOLD

        results[test_key] = {
            "comparison":    f"{abl_a} vs {abl_b}",
            "description":   description,
            "accuracy_a":    round(acc_a, 4),
            "accuracy_b":    round(acc_b, 4),
            "mcnemar":       mc,
            "cohens_h":      round(h, 4),
            "p_corrected_threshold": BONFERRONI_THRESHOLD,
            "significant_after_bonferroni": significant,
        }
        logger.info(
            f"{test_key} ({abl_a} vs {abl_b}): "
            f"p={mc['p_value']:.5f} {'*SIGNIFICANT*' if significant else '(ns)'}"
        )

    return results
