"""
src/training/temperature_scaling.py

Post-hoc temperature scaling for calibration.
Fits scalar T on validation logits/labels using L-BFGS.

Spec reference: algorithm_spec.md §9.2
  ŷ_cal = σ(logit(ŷ) / T) = σ(z_raw / T)

Implementation note (IMPORTANT-2 from technical_review.md):
  Temperature is applied to the pre-sigmoid logit z_raw, not to ŷ directly.
  This avoids the edge case at ŷ ∈ {0, 1}.

I-7: In cross-validation mode, temperature is learned PER FOLD on that fold's
  validation partition and applied only to that fold's test predictions.
"""
from __future__ import annotations

import numpy as np
import torch
import torch.nn as nn
from scipy.optimize import minimize

from src.utils.logging_utils import get_logger

logger = get_logger(__name__)


def fit_temperature(
    val_logits: np.ndarray,   # pre-sigmoid logits on validation set (N_val,)
    val_labels: np.ndarray,   # binary labels (N_val,)
) -> float:
    """
    Learn scalar temperature T ∈ (0, ∞) by minimizing NLL on validation logits.
    Uses scipy L-BFGS-B.

    Returns:
        T (float) — temperature scaling factor.
    """
    def nll(log_T: float) -> float:
        T = np.exp(log_T)   # ensure T > 0
        calibrated_logits = val_logits / T
        # Binary cross-entropy
        probs = 1.0 / (1.0 + np.exp(-calibrated_logits))
        probs = np.clip(probs, 1e-7, 1 - 1e-7)
        return -float(np.mean(
            val_labels * np.log(probs) + (1 - val_labels) * np.log(1 - probs)
        ))

    result = minimize(nll, x0=[0.0], method="L-BFGS-B")
    T = float(np.exp(result.x[0]))
    logger.info(f"Temperature scaling: T={T:.4f} (val NLL={result.fun:.5f})")
    return T


def apply_temperature(logits: np.ndarray, T: float) -> np.ndarray:
    """
    Apply temperature scaling: ŷ_cal = σ(logit / T).
    T=1.0 leaves predictions unchanged.
    """
    calibrated_logits = logits / T
    return (1.0 / (1.0 + np.exp(-calibrated_logits))).astype(np.float32)
