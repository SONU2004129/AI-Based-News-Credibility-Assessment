"""
scripts/run_m3_independence.py

Execute Module M3: Pairwise Source Independence Modeling on all encoded dataset records.
Computes and caches:
  - phi_matrix in R^(N x N)
  - w_raw in R^N
  - w_bar in R^N (normalized, sum=1.0)

Generates comprehensive statistical analysis:
  - phi distribution across all pairs
  - w_bar and w_raw distribution across all articles
  - Same-domain vs cross-domain redundancy comparison
  - Extreme redundancy cases (w_i = eps)
  - Full Gate G3 verification

Saves:
  data/processed/independence_weights/<claim_id>_weights.json
  experiments/analysis/m3_independence_report.json
"""
from __future__ import annotations

import sys
import time
from pathlib import Path
from typing import Any
import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.models.independence_proxy import (
    compute_independence_weights, run_independence_proxy_for_claim,
    WEIGHTS_DIR, BETA_1, BETA_2, BETA_3, TAU, EPS,
)
from src.data.multifc_loader import load_multifc_split
from src.data.emergent_loader import load_emergent
from src.utils.data_io import load_npz, save_json, exists
from src.utils.logging_utils import get_logger

logger = get_logger("m3_runner")
ENCODED_DIR = Path("data/processed/encoded")
REPORT_PATH = Path("experiments/analysis/m3_independence_report.json")


def run_m3_suite() -> dict[str, Any]:
    logger.info("Loading all claim records and metadata for M3 execution...")
    pomt_dev = {c["claim_id"]: c for c in load_multifc_split("dev", portal="pomt", filter_ambiguous=True)}
    pomt_train = {c["claim_id"]: c for c in load_multifc_split("train", portal="pomt", filter_ambiguous=True)}
    emergent = {c["claim_id"]: c for c in load_emergent(filter_unknown=False)}

    all_claim_meta = {**pomt_dev, **pomt_train, **emergent}
    logger.info(f"Loaded metadata for {len(all_claim_meta)} unique claims.")

    # Find all encoded files
    encoded_files = sorted(list(ENCODED_DIR.glob("*.npz")))
    total_claims = len(encoded_files)
    logger.info(f"Found {total_claims} encoded claim files in {ENCODED_DIR}.")

    t0 = time.time()

    all_phi_values = []
    same_domain_phi_values = []
    cross_domain_phi_values = []

    all_w_raw_values = []
    all_w_bar_values = []

    claims_processed = 0
    total_evidence_count = 0
    total_pairs_count = 0
    norm_check_failures = 0
    extreme_redundancy_articles = 0  # w_raw <= eps * 1.5
    high_independence_articles = 0   # w_raw >= 0.80

    sample_claim_reports = []

    for idx, fpath in enumerate(encoded_files, start=1):
        cid = fpath.stem
        enc_data = load_npz(fpath)
        e_a = enc_data["e_hat_articles"]
        n_ev = len(e_a)
        total_evidence_count += n_ev

        meta = all_claim_meta.get(cid)
        articles = meta.get("articles", []) if meta else []

        # If metadata is missing or lengths differ, create placeholder metadata with available ranks
        if len(articles) != n_ev:
            articles = [{"domain": f"unknown_{i}", "publish_date": None} for i in range(n_ev)]

        # Compute M3 weights
        res = compute_independence_weights(
            articles=articles,
            e_hat_articles=e_a,
            beta_1=BETA_1,
            beta_2=BETA_2,
            beta_3=BETA_3,
            tau=TAU,
            eps=EPS,
        )

        res["claim_id"] = cid
        out_path = WEIGHTS_DIR / f"{cid}_weights.json"
        save_json(res, out_path)
        claims_processed += 1

        w_raw = res["w_raw"]
        w_bar = res["w_bar"]
        phi_mat = res["phi_matrix"]

        # Verify normalization
        if n_ev > 0:
            w_sum = sum(w_bar)
            if abs(w_sum - 1.0) > 1e-5:
                norm_check_failures += 1

        # Collect metrics
        all_w_raw_values.extend(w_raw)
        all_w_bar_values.extend(w_bar)

        for w in w_raw:
            if w <= EPS + 1e-4:
                extreme_redundancy_articles += 1
            elif w >= 0.80:
                high_independence_articles += 1

        # Analyze pairwise phi values
        for i in range(n_ev):
            for j in range(i + 1, n_ev):
                p_val = phi_mat[i][j]
                all_phi_values.append(p_val)
                total_pairs_count += 1
                dom_i = articles[i].get("domain", "").lower().replace("www.", "")
                dom_j = articles[j].get("domain", "").lower().replace("www.", "")
                if dom_i and dom_j and dom_i == dom_j:
                    same_domain_phi_values.append(p_val)
                else:
                    cross_domain_phi_values.append(p_val)

        if len(sample_claim_reports) < 5 and n_ev >= 4:
            sample_claim_reports.append({
                "claim_id": cid,
                "claim_text": meta["claim_text"][:90] + "..." if meta else "",
                "n_evidence": n_ev,
                "domains": [art.get("domain", "") for art in articles[:6]],
                "w_raw": [round(w, 4) for w in w_raw],
                "w_bar": [round(w, 4) for w in w_bar],
                "mean_phi": round(float(np.mean(phi_mat)), 4) if n_ev > 1 else 0.0,
            })

        if idx % 500 == 0 or idx == total_claims:
            elapsed = time.time() - t0
            logger.info(f"Progress: {idx}/{total_claims} claims processed ({elapsed:.2f}s)")

    total_time = time.time() - t0

    # Summary Statistics Calculation
    def calc_stats(arr: list[float]) -> dict[str, float]:
        if not arr:
            return {"mean": 0.0, "std": 0.0, "median": 0.0, "min": 0.0, "max": 0.0, "q25": 0.0, "q75": 0.0}
        a = np.array(arr)
        return {
            "mean":   round(float(np.mean(a)), 4),
            "std":    round(float(np.std(a)), 4),
            "median": round(float(np.median(a)), 4),
            "min":    round(float(np.min(a)), 4),
            "max":    round(float(np.max(a)), 4),
            "q25":    round(float(np.percentile(a, 25)), 4),
            "q75":    round(float(np.percentile(a, 75)), 4),
        }

    phi_stats = calc_stats(all_phi_values)
    same_dom_stats = calc_stats(same_domain_phi_values)
    cross_dom_stats = calc_stats(cross_domain_phi_values)
    w_raw_stats = calc_stats(all_w_raw_values)
    w_bar_stats = calc_stats(all_w_bar_values)

    gate_g3_pass = (norm_check_failures == 0) and (claims_processed == total_claims)

    report = {
        "gate_status":                   "PASS" if gate_g3_pass else "FAIL",
        "total_claims_processed":        claims_processed,
        "total_evidence_items":          total_evidence_count,
        "total_pairs_evaluated":         total_pairs_count,
        "processing_time_seconds":       round(total_time, 2),
        "throughput_claims_sec":         round(claims_processed / total_time, 2),
        "hyperparameters": {
            "beta_1_semantic":  BETA_1,
            "beta_2_temporal":  BETA_2,
            "beta_3_outlet":    BETA_3,
            "tau_seconds":      TAU,
            "epsilon_floor":    EPS,
        },
        "phi_distribution_all_pairs":    phi_stats,
        "phi_same_domain_pairs":         same_dom_stats,
        "same_domain_pairs_count":       len(same_domain_phi_values),
        "phi_cross_domain_pairs":        cross_dom_stats,
        "cross_domain_pairs_count":      len(cross_domain_phi_values),
        "w_raw_distribution":            w_raw_stats,
        "w_bar_distribution":            w_bar_stats,
        "extreme_redundancy_count_w_le_eps": extreme_redundancy_articles,
        "extreme_redundancy_percentage": round(100.0 * extreme_redundancy_articles / max(1, total_evidence_count), 2),
        "high_independence_count_w_ge_08": high_independence_articles,
        "high_independence_percentage":  round(100.0 * high_independence_articles / max(1, total_evidence_count), 2),
        "normalization_check_failures":  norm_check_failures,
        "sample_claims":                 sample_claim_reports,
    }

    save_json(report, REPORT_PATH)
    logger.info(f"Saved M3 report to: {REPORT_PATH}")
    return report


if __name__ == "__main__":
    rep = run_m3_suite()
    print("\n" + "=" * 80)
    print(f"MODULE M3 INDEPENDENCE PROXY SUMMARY (Gate Status: {rep['gate_status']})")
    print("=" * 80)
    print(f"Claims Processed:        {rep['total_claims_processed']}")
    print(f"Evidence Items Weighted: {rep['total_evidence_items']}")
    print(f"Pairwise Pairs Evaluated:{rep['total_pairs_evaluated']}")
    print(f"Processing Time:         {rep['processing_time_seconds']}s ({rep['throughput_claims_sec']} claims/s)")
    print(f"Norm Check Failures:     {rep['normalization_check_failures']}")
    print("-" * 80)
    print(f"Pairwise Non-Independence Score phi:")
    print(f"  All Pairs:             Mean = {rep['phi_distribution_all_pairs']['mean']:.4f}, Median = {rep['phi_distribution_all_pairs']['median']:.4f}, Std = {rep['phi_distribution_all_pairs']['std']:.4f}")
    print(f"  Same-Domain Pairs:     Mean = {rep['phi_same_domain_pairs']['mean']:.4f} (N = {rep['same_domain_pairs_count']})")
    print(f"  Cross-Domain Pairs:    Mean = {rep['phi_cross_domain_pairs']['mean']:.4f} (N = {rep['cross_domain_pairs_count']})")
    print("-" * 80)
    print(f"Article Independence Weights:")
    print(f"  Raw w_i:               Mean = {rep['w_raw_distribution']['mean']:.4f}, Median = {rep['w_raw_distribution']['median']:.4f}")
    print(f"  Normalized w_bar_i:    Mean = {rep['w_bar_distribution']['mean']:.4f}, Median = {rep['w_bar_distribution']['median']:.4f}")
    print(f"  Extreme Redundancy:    {rep['extreme_redundancy_count_w_le_eps']} articles ({rep['extreme_redundancy_percentage']}%)")
    print(f"  High Independence:     {rep['high_independence_count_w_ge_08']} articles ({rep['high_independence_percentage']}%)")
    print("=" * 80)
