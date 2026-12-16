"""
src/models/independence_proxy.py

Module M3: Pairwise Source Independence Modeling
Computes pairwise redundancy phi(a_i, a_j) and per-article independence
weights w_i, then normalizes to w_bar_i.

Spec reference: research/algorithm_spec.md §5.1–§5.5

Key mathematical requirements:
  - phi(a_i, a_j) = beta_1 * phi_sem + beta_2 * phi_tmp + beta_3 * phi_out
  - phi_sem(a_i, a_j) = (dot(e_i, e_j) + 1) / 2 in [0, 1]
  - phi_tmp(a_i, a_j) = exp(-|t_i - t_j| / tau) in (0, 1] (0.5 if timestamp missing)
  - phi_out(a_i, a_j) = 1 if domain_i == domain_j else 0
  - Default weights: beta_1 = 0.5, beta_2 = 0.3, beta_3 = 0.2, tau = 3600.0s
  - w_1 = 1.0
  - w_i = max(1.0 - max_{j < i} phi(a_j, a_i), eps) for i >= 2 (if missing timestamp: w_i = max(0.5, eps))
  - C-1: Weight floor eps = 0.01 applied before normalization
  - Normalization: w_bar_i = w_i / sum_{k=1}^N w_k
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np

from src.utils.logging_utils import get_logger
from src.utils.data_io import save_json, load_json, exists

logger = get_logger(__name__)

WEIGHTS_DIR = Path("data/processed/independence_weights")

# Default hyperparameters (locked in algorithm_spec.md §5.2)
BETA_1 = 0.5    # semantic similarity weight
BETA_2 = 0.3    # temporal proximity weight
BETA_3 = 0.2    # outlet overlap weight
TAU    = 3600.0 # temporal decay constant (seconds = 1 hour)
EPS    = 0.01   # weight floor (Spec C-1)


def parse_timestamp(date_val: Any) -> float | None:
    """Parse ISO date string, Unix timestamp or None. Returns Unix timestamp float or None."""
    if date_val is None or date_val == "":
        return None
    if isinstance(date_val, (int, float)):
        return float(date_val)
    if isinstance(date_val, str):
        date_str = date_val.strip()
        if not date_str or date_str.lower() in ("none", "null", "nan"):
            return None
        try:
            # Handle full ISO format or YYYY-MM-DD
            dt = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt.timestamp()
        except ValueError:
            return None
    return None


def phi_sem(e_i: np.ndarray, e_j: np.ndarray) -> float:
    """Semantic similarity component: cosine similarity re-scaled to [0, 1]."""
    # e_i, e_j are L2-normalized float32 vectors in R^768
    cos = float(np.dot(e_i, e_j))
    # Clip numerical precision bounds to [-1.0, 1.0]
    cos = max(-1.0, min(1.0, cos))
    return (cos + 1.0) / 2.0


def phi_tmp(t_i: float | None, t_j: float | None, tau: float = TAU) -> float:
    """Temporal proximity component: exp(-|t_i - t_j| / tau) in (0, 1]. Fallback to 0.5 if missing."""
    if t_i is None or t_j is None:
        return 0.5  # Maximum uncertainty default per Spec §5.3
    dt = abs(t_i - t_j)
    return float(np.exp(-dt / tau))


def phi_out(s_i: str, s_j: str) -> float:
    """Outlet overlap indicator: 1.0 if same non-empty domain, else 0.0."""
    if not s_i or not s_j:
        return 0.0
    dom_i = s_i.strip().lower().replace("www.", "")
    dom_j = s_j.strip().lower().replace("www.", "")
    if not dom_i or not dom_j:
        return 0.0
    return 1.0 if dom_i == dom_j else 0.0


def pairwise_phi(
    e_i: np.ndarray,
    e_j: np.ndarray,
    t_i: float | None,
    t_j: float | None,
    s_i: str,
    s_j: str,
    beta_1: float = BETA_1,
    beta_2: float = BETA_2,
    beta_3: float = BETA_3,
    tau: float = TAU,
) -> float:
    """
    Compute pairwise non-independence score phi(a_i, a_j) in [0, 1].
    phi = beta_1 * phi_sem + beta_2 * phi_tmp + beta_3 * phi_out
    """
    p_sem = phi_sem(e_i, e_j)
    p_tmp = phi_tmp(t_i, t_j, tau)
    p_out = phi_out(s_i, s_j)
    score = beta_1 * p_sem + beta_2 * p_tmp + beta_3 * p_out
    return float(np.clip(score, 0.0, 1.0))


def compute_independence_weights(
    articles: list[dict[str, Any]],
    e_hat_articles: np.ndarray,     # (N, 768) L2-normalized SBERT embeddings
    beta_1: float = BETA_1,
    beta_2: float = BETA_2,
    beta_3: float = BETA_3,
    tau: float = TAU,
    eps: float = EPS,
) -> dict[str, Any]:
    """
    Algorithm: ComputeIndependenceWeights (Spec §5.5)

    Input:
      articles: list of N article metadata dicts (with optional 'seendate_iso', 'publish_date', 'domain')
      e_hat_articles: (N, 768) L2-normalized SBERT embeddings
      beta_1, beta_2, beta_3: component weights (sum to 1.0)
      tau: temporal decay constant (default: 3600s)
      eps: weight floor (default: 0.01)

    Output dict:
      w_raw: (N,) raw independence weights
      w_bar: (N,) normalized independence weights (sum to 1.0)
      phi_matrix: (N, N) full pairwise phi matrix
      n: int (number of evidence items)
    """
    n = len(articles)
    if n == 0 or e_hat_articles.shape[0] == 0:
        return {
            "w_raw": [],
            "w_bar": [],
            "phi_matrix": [],
            "n": 0,
        }

    assert e_hat_articles.shape[0] == n, (
        f"Mismatch: {n} articles metadata but {e_hat_articles.shape[0]} embeddings"
    )

    if n == 1:
        return {
            "w_raw": [1.0],
            "w_bar": [1.0],
            "phi_matrix": [[0.0]],
            "n": 1,
        }

    # Extract timestamps and domain strings
    timestamps: list[float | None] = []
    outlets: list[str] = []

    for art in articles:
        ts = parse_timestamp(art.get("seendate_iso") or art.get("publish_date") or art.get("timestamp"))
        timestamps.append(ts)
        outlets.append(art.get("domain", "") or art.get("source", ""))

    # Pairwise non-independence matrix phi in R^(N x N)
    phi_matrix = np.zeros((n, n), dtype=np.float32)
    w_raw = np.ones(n, dtype=np.float32)  # Step 3: w_1 = 1.0

    # Step 4: Compute for i = 2 to N (0-indexed: 1 to n-1)
    for i in range(1, n):
        phi_max = 0.0
        for j in range(i):
            phi_ji = pairwise_phi(
                e_hat_articles[j], e_hat_articles[i],
                timestamps[j], timestamps[i],
                outlets[j], outlets[i],
                beta_1=beta_1, beta_2=beta_2, beta_3=beta_3, tau=tau,
            )
            phi_matrix[j, i] = phi_ji
            phi_matrix[i, j] = phi_ji  # Symmetric for reference
            if phi_ji > phi_max:
                phi_max = phi_ji

        # Step 4h: w_i = 1 - phi_max
        raw_w = 1.0 - phi_max

        # Step 4i: If timestamp(a_i) is missing: w_i = 0.5
        if timestamps[i] is None:
            raw_w = 0.5

        # Step 4j: w_i = max(w_i, eps) (apply weight floor)
        w_raw[i] = max(raw_w, eps)

    # Apply floor to w_1 as well
    w_raw[0] = max(w_raw[0], eps)

    # Step 5: Normalize
    w_sum = float(w_raw.sum())
    if w_sum <= 0:
        # Step 5a: Defensive fallback to 1/N
        w_bar = np.full(n, 1.0 / n, dtype=np.float32)
    else:
        # Step 5b: w_bar_i = w_i / w_sum
        w_bar = (w_raw / w_sum).astype(np.float32)

    return {
        "w_raw":      w_raw.tolist(),
        "w_bar":      w_bar.tolist(),
        "phi_matrix": phi_matrix.tolist(),
        "n":          n,
    }


def run_independence_proxy_for_claim(
    claim_id: str,
    articles: list[dict[str, Any]],
    e_hat_articles: np.ndarray,
    beta_1: float = BETA_1,
    beta_2: float = BETA_2,
    beta_3: float = BETA_3,
    tau: float = TAU,
    eps: float = EPS,
    save_dir: Path = WEIGHTS_DIR,
    skip_if_exists: bool = True,
) -> dict[str, Any]:
    """Compute and cache independence weights for a single claim record."""
    save_dir.mkdir(parents=True, exist_ok=True)
    out_path = save_dir / f"{claim_id}_weights.json"

    if skip_if_exists and exists(out_path):
        return load_json(out_path)

    result = compute_independence_weights(
        articles=articles,
        e_hat_articles=e_hat_articles,
        beta_1=beta_1,
        beta_2=beta_2,
        beta_3=beta_3,
        tau=tau,
        eps=eps,
    )
    result["claim_id"] = claim_id
    save_json(result, out_path)
    return result
