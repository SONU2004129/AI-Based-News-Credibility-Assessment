"""
src/models/aggregator.py

M5: Independence-Weighted Evidence Aggregation
Computes r_i (relevance attention), ã_i (independence-modulated weights),
z_ev (weighted evidence vector), and the full feature vector z.

Spec reference: algorithm_spec.md §7.1

Key design points:
  C-3: Population std (denominator N, not N-1) for std(ã).
  C-1: Division-by-zero guard for ã_i denominator is extremely unlikely
       (requires all w̄_i = 0 which cannot happen after floor), but we add
       a defensive check.
"""
from __future__ import annotations

from typing import Literal
import numpy as np


ABLATION_TYPE = Literal["A0", "A1", "A2", "A3", "A4", "A4b", "A5"]
D_H   = 768      # RoBERTa hidden dimension
N_MAX = 10       # normalization denominator for N/N_max


def compute_relevance_scores(
    h_claim: np.ndarray,       # (D_H,)
    h_articles: np.ndarray,    # (N, D_H)
) -> np.ndarray:
    """
    Compute softmax attention scores r_i = softmax(h_c · h_i / √d_h).
    Returns (N,) array summing to 1.
    """
    d_h = h_claim.shape[0]
    raw_scores = h_articles @ h_claim / np.sqrt(d_h)  # (N,)
    # Softmax (numerically stable)
    shifted = raw_scores - raw_scores.max()
    exp_scores = np.exp(shifted)
    return (exp_scores / exp_scores.sum()).astype(np.float32)


def compute_attention_weights(
    r: np.ndarray,          # (N,) relevance scores
    w_bar: np.ndarray,      # (N,) normalized independence weights
    ablation: ABLATION_TYPE,
) -> np.ndarray:
    """
    Compute final attention weights ã_i for the given ablation.

      A0:  no articles → not called
      A1:  uniform 1/N (ignore r_i and w̄_i)
      A2, A3: ã_i = r_i (softmax attention only, no independence weighting)
      A4, A4b, A5: ã_i = r_i · w̄_i / Σ_j r_j·w̄_j

    Returns (N,) array.
    """
    n = len(r)
    assert n > 0

    if ablation == "A1":
        return np.full(n, 1.0 / n, dtype=np.float32)

    if ablation in ("A2", "A3"):
        return r.astype(np.float32)  # r already sums to 1 (softmax)

    # A4, A4b, A5: independence-modulated
    raw_attn = r * w_bar
    denom = float(raw_attn.sum())
    if denom == 0:
        # Defensive fallback (should not occur after weight floor C-1)
        return np.full(n, 1.0 / n, dtype=np.float32)
    return (raw_attn / denom).astype(np.float32)


def assemble_z_vector(
    h_claim: np.ndarray,        # (D_H,) = (768,)
    h_articles: np.ndarray,     # (N, D_H)
    w_bar: np.ndarray,          # (N,) normalized independence weights
    kappa_c: float,             # global contradiction scalar
    ablation: ABLATION_TYPE,
    n_max: int = N_MAX,
) -> dict[str, np.ndarray | float]:
    """
    Assemble the full feature vector z ∈ ℝ^(2·D_H + 3) for ablations A1–A5.
    For A0, returns h_claim only (∈ ℝ^D_H).

    z = [h_c ‖ z_ev ‖ κ_c ‖ std_pop(ã) ‖ N/N_max]

    C-3: std_pop uses denominator N (population std), defined for N=1 (→ 0).

    Returns dict:
        z           (np.ndarray) — full feature vector
        r           (np.ndarray) — relevance scores (N,)
        a_tilde     (np.ndarray) — final attention weights (N,)
        z_ev        (np.ndarray) — weighted evidence vector (D_H,)
        std_attn    float
    """
    n = len(h_articles)

    if ablation == "A0" or n == 0:
        # Claim-only: z = h_claim
        return {
            "z":       h_claim.astype(np.float32),
            "r":       np.array([], dtype=np.float32),
            "a_tilde": np.array([], dtype=np.float32),
            "z_ev":    np.zeros(D_H, dtype=np.float32),
            "std_attn": 0.0,
        }

    # Relevance scores
    r = compute_relevance_scores(h_claim, h_articles)   # (N,)

    # Attention weights (ablation-specific)
    a_tilde = compute_attention_weights(r, w_bar, ablation)  # (N,)

    # Weighted evidence vector
    z_ev = (a_tilde[:, None] * h_articles).sum(axis=0)    # (D_H,)

    # C-3: Population standard deviation (denominator N)
    std_attn = float(np.sqrt(np.mean((a_tilde - a_tilde.mean()) ** 2)))

    # κ_c feature (0 for ablations without contradiction: A1, A2, A4)
    kappa_feat = kappa_c if ablation in ("A3", "A4b", "A5") else 0.0

    # Normalized article count
    n_norm = float(n) / float(n_max)

    # Concatenate: [h_c ‖ z_ev ‖ κ_c ‖ std ‖ N/N_max]
    z = np.concatenate([
        h_claim.astype(np.float32),
        z_ev.astype(np.float32),
        np.array([kappa_feat, std_attn, n_norm], dtype=np.float32),
    ])  # (2·D_H + 3,) = (1539,)

    return {
        "z":        z,
        "r":        r,
        "a_tilde":  a_tilde,
        "z_ev":     z_ev,
        "std_attn": std_attn,
    }
