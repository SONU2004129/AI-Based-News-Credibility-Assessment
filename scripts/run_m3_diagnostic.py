"""
scripts/run_m3_diagnostic.py

Diagnostic audit of Module M3 over the 1,800-claim dataset.
Measures:
  1. Valid vs missing timestamps per evidence item
  2. Claims where all evidence timestamps are missing
  3. Distribution of w_i = 0.5 fallback usage
  4. Percentage of evidence items whose final raw w_i differs from 0.5
  5. Component-wise distributions for phi_sem, phi_tmp, phi_out separately
  6. Distribution of final normalized w_bar
  7. Number of claims where first-article priority (w_1 = 1) dominates
  8. Breakdown separately for MultiFC and Emergent

Saves to: experiments/analysis/m3_timestamp_diagnostic.json
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any
import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.models.independence_proxy import (
    parse_timestamp, phi_sem, phi_tmp, phi_out, pairwise_phi,
    compute_independence_weights, BETA_1, BETA_2, BETA_3, TAU, EPS,
)
from src.data.multifc_loader import load_multifc_split
from src.data.emergent_loader import load_emergent
from src.utils.data_io import load_npz, save_json, load_json

ENCODED_DIR = Path("data/processed/encoded")
WEIGHTS_DIR = Path("data/processed/independence_weights")
OUTPUT_PATH = Path("experiments/analysis/m3_timestamp_diagnostic.json")


def calc_stats(arr: list[float]) -> dict[str, float]:
    if not arr:
        return {"mean": 0.0, "std": 0.0, "median": 0.0, "min": 0.0, "max": 0.0, "q25": 0.0, "q75": 0.0}
    a = np.array(arr, dtype=np.float64)
    return {
        "mean":   round(float(np.mean(a)), 4),
        "std":    round(float(np.std(a)), 4),
        "median": round(float(np.median(a)), 4),
        "min":    round(float(np.min(a)), 4),
        "max":    round(float(np.max(a)), 4),
        "q25":    round(float(np.percentile(a, 25)), 4),
        "q75":    round(float(np.percentile(a, 75)), 4),
    }


def analyze_subset(claim_ids: list[str], all_meta: dict[str, Any], subset_name: str) -> dict[str, Any]:
    total_claims = len(claim_ids)
    total_evidence = 0
    valid_ts_evidence = 0
    missing_ts_evidence = 0
    claims_all_ts_missing = 0
    claims_some_ts_valid = 0

    wi_equals_05_count = 0
    wi_diff_05_count = 0
    w1_count = 0

    all_phi_sem = []
    all_phi_tmp = []
    all_phi_out = []
    all_w_raw = []
    all_w_bar = []

    # Dominance metric: w_1 normalized weight >= 2 * (1 / N) (meaning w_1 receives 2x the average share)
    # and w_1 normalized weight >= 0.25 for N >= 4
    w1_dominant_claims_2x_avg = 0
    w1_dominant_claims_ge_03 = 0

    for cid in claim_ids:
        enc_path = ENCODED_DIR / f"{cid}.npz"
        weight_path = WEIGHTS_DIR / f"{cid}_weights.json"
        if not enc_path.exists() or not weight_path.exists():
            continue

        enc_data = load_npz(enc_path)
        e_a = enc_data["e_hat_articles"]
        n_ev = len(e_a)
        total_evidence += n_ev

        meta = all_meta.get(cid, {})
        articles = meta.get("articles", [])
        if len(articles) != n_ev:
            articles = [{"domain": f"unknown_{i}", "publish_date": None} for i in range(n_ev)]

        # Extract timestamps
        timestamps = [parse_timestamp(art.get("seendate_iso") or art.get("publish_date") or art.get("timestamp")) for art in articles]
        domains = [art.get("domain", "") or art.get("source", "") for art in articles]

        valid_in_claim = sum(1 for t in timestamps if t is not None)
        missing_in_claim = n_ev - valid_in_claim

        valid_ts_evidence += valid_in_claim
        missing_ts_evidence += missing_in_claim

        if valid_in_claim == 0:
            claims_all_ts_missing += 1
        else:
            claims_some_ts_valid += 1

        weight_data = load_json(weight_path)
        w_raw = weight_data["w_raw"]
        w_bar = weight_data["w_bar"]

        all_w_raw.extend(w_raw)
        all_w_bar.extend(w_bar)

        for idx, w in enumerate(w_raw):
            if idx == 0:
                w1_count += 1
            else:
                if abs(w - 0.5) < 1e-4:
                    wi_equals_05_count += 1
                else:
                    wi_diff_05_count += 1

        # Check first-article dominance
        if n_ev >= 2 and len(w_bar) >= 2:
            avg_share = 1.0 / n_ev
            if w_bar[0] >= 2.0 * avg_share:
                w1_dominant_claims_2x_avg += 1
            if w_bar[0] >= 0.30:
                w1_dominant_claims_ge_03 += 1

        # Calculate component-wise phi for each pair
        for i in range(n_ev):
            for j in range(i + 1, n_ev):
                p_s = phi_sem(e_a[i], e_a[j])
                p_t = phi_tmp(timestamps[i], timestamps[j], TAU)
                p_o = phi_out(domains[i], domains[j])
                all_phi_sem.append(p_s)
                all_phi_tmp.append(p_t)
                all_phi_out.append(p_o)

    valid_ts_pct = round(100.0 * valid_ts_evidence / max(1, total_evidence), 2)
    missing_ts_pct = round(100.0 * missing_ts_evidence / max(1, total_evidence), 2)
    claims_all_ts_missing_pct = round(100.0 * claims_all_ts_missing / max(1, total_claims), 2)
    
    non_first_evidence = wi_equals_05_count + wi_diff_05_count
    wi_05_pct = round(100.0 * wi_equals_05_count / max(1, non_first_evidence), 2)
    wi_diff_05_pct = round(100.0 * wi_diff_05_count / max(1, non_first_evidence), 2)

    return {
        "subset_name": subset_name,
        "total_claims": total_claims,
        "total_evidence_items": total_evidence,
        "valid_timestamp_items": valid_ts_evidence,
        "valid_timestamp_percentage": valid_ts_pct,
        "missing_timestamp_items": missing_ts_evidence,
        "missing_timestamp_percentage": missing_ts_pct,
        "claims_all_timestamps_missing": claims_all_ts_missing,
        "claims_all_timestamps_missing_percentage": claims_all_ts_missing_pct,
        "claims_with_some_valid_timestamps": claims_some_ts_valid,
        "non_first_evidence_items": non_first_evidence,
        "wi_equals_05_fallback_count": wi_equals_05_count,
        "wi_equals_05_fallback_percentage": wi_05_pct,
        "wi_differs_from_05_count": wi_diff_05_count,
        "wi_differs_from_05_percentage": wi_diff_05_pct,
        "first_article_count_w1_equals_1": w1_count,
        "w1_dominant_claims_2x_avg_count": w1_dominant_claims_2x_avg,
        "w1_dominant_claims_2x_avg_percentage": round(100.0 * w1_dominant_claims_2x_avg / max(1, total_claims), 2),
        "w1_dominant_claims_ge_03_count": w1_dominant_claims_ge_03,
        "w1_dominant_claims_ge_03_percentage": round(100.0 * w1_dominant_claims_ge_03 / max(1, total_claims), 2),
        "total_pairs_evaluated": len(all_phi_sem),
        "phi_sem_distribution": calc_stats(all_phi_sem),
        "phi_tmp_distribution": calc_stats(all_phi_tmp),
        "phi_out_distribution": calc_stats(all_phi_out),
        "w_raw_distribution": calc_stats(all_w_raw),
        "w_bar_distribution": calc_stats(all_w_bar),
    }


def run_full_diagnostic():
    print("=" * 80)
    print("RUNNING M3 TIMESTAMP & INDEPENDENCE PROXY DIAGNOSTIC AUDIT")
    print("=" * 80)

    pomt_dev = {c["claim_id"]: c for c in load_multifc_split("dev", portal="pomt", filter_ambiguous=True)}
    pomt_train = {c["claim_id"]: c for c in load_multifc_split("train", portal="pomt", filter_ambiguous=True)}
    emergent = {c["claim_id"]: c for c in load_emergent(filter_unknown=False)}

    all_meta = {**pomt_dev, **pomt_train, **emergent}

    all_encoded_cids = sorted([f.stem for f in ENCODED_DIR.glob("*.npz")])
    multifc_cids = [cid for cid in all_encoded_cids if cid.startswith("pomt-")]
    emergent_cids = [cid for cid in all_encoded_cids if cid.startswith("emergent-")]

    print(f"Total encoded claims: {len(all_encoded_cids)}")
    print(f"MultiFC claims: {len(multifc_cids)}")
    print(f"Emergent claims: {len(emergent_cids)}")

    full_results = analyze_subset(all_encoded_cids, all_meta, "Overall (MultiFC + Emergent)")
    multifc_results = analyze_subset(multifc_cids, all_meta, "MultiFC (PolitiFact)")
    emergent_results = analyze_subset(emergent_cids, all_meta, "Emergent")

    diagnostic_report = {
        "diagnostic_summary": {
            "total_claims": len(all_encoded_cids),
            "multifc_claims": len(multifc_cids),
            "emergent_claims": len(emergent_cids),
            "hyperparameters_locked": {
                "beta_1_semantic": BETA_1,
                "beta_2_temporal": BETA_2,
                "beta_3_outlet": BETA_3,
                "tau_seconds": TAU,
                "epsilon_floor": EPS,
            },
        },
        "overall": full_results,
        "multifc": multifc_results,
        "emergent": emergent_results,
    }

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    save_json(diagnostic_report, OUTPUT_PATH)
    print(f"Saved diagnostic report to: {OUTPUT_PATH}")

    # Print summary tables
    for res in [full_results, multifc_results, emergent_results]:
        print("\n" + "=" * 80)
        print(f"DIAGNOSTIC REPORT: {res['subset_name']}")
        print("=" * 80)
        print(f"Claims Count:               {res['total_claims']}")
        print(f"Evidence Items:             {res['total_evidence_items']}")
        print(f"Valid Timestamps:           {res['valid_timestamp_items']} ({res['valid_timestamp_percentage']}%)")
        print(f"Missing Timestamps:         {res['missing_timestamp_items']} ({res['missing_timestamp_percentage']}%)")
        print(f"Claims All Timestamps Missing: {res['claims_all_timestamps_missing']} ({res['claims_all_timestamps_missing_percentage']}%)")
        print(f"Non-First Evidence Items:   {res['non_first_evidence_items']}")
        print(f"  w_i = 0.5 (Missing TS):   {res['wi_equals_05_fallback_count']} ({res['wi_equals_05_fallback_percentage']}%)")
        print(f"  w_i != 0.5 (Active M3):   {res['wi_differs_from_05_count']} ({res['wi_differs_from_05_percentage']}%)")
        print(f"w_1 Dominant Claims (>=2x avg share): {res['w1_dominant_claims_2x_avg_count']} ({res['w1_dominant_claims_2x_avg_percentage']}%)")
        print("-" * 80)
        print("Component Distributions:")
        print(f"  phi_sem (Semantic):       Mean={res['phi_sem_distribution']['mean']:.4f}, Median={res['phi_sem_distribution']['median']:.4f}, Std={res['phi_sem_distribution']['std']:.4f}")
        print(f"  phi_tmp (Temporal):       Mean={res['phi_tmp_distribution']['mean']:.4f}, Median={res['phi_tmp_distribution']['median']:.4f}, Std={res['phi_tmp_distribution']['std']:.4f}")
        print(f"  phi_out (Outlet/Domain):  Mean={res['phi_out_distribution']['mean']:.4f}, Median={res['phi_out_distribution']['median']:.4f}, Std={res['phi_out_distribution']['std']:.4f}")
        print("-" * 80)
        print("Weight Distributions:")
        print(f"  Raw w_i:                  Mean={res['w_raw_distribution']['mean']:.4f}, Median={res['w_raw_distribution']['median']:.4f}, Std={res['w_raw_distribution']['std']:.4f}")
        print(f"  Normalized w_bar:         Mean={res['w_bar_distribution']['mean']:.4f}, Median={res['w_bar_distribution']['median']:.4f}, Std={res['w_bar_distribution']['std']:.4f}")
        print("=" * 80)

    return diagnostic_report


if __name__ == "__main__":
    run_full_diagnostic()
