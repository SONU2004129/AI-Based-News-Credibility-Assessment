"""
scripts/run_m4_contradiction.py

Batch runner for Module M4: Contradiction Detection.
Processes all evaluation claims:
  1. MultiFC Dev (1,209 claims)
  2. MultiFC Train Subset (291 claims)
  3. Emergent (300 claims)
  Total: 1,800 claims

Extracts top 3 sentences per evidence document, evaluates pairwise contradiction
with frozen DeBERTa-v3-large NLI, builds symmetric matrix K_sym, and computes kappa_c.

Caches outputs to: data/processed/contradiction/<claim_id>_contradiction.json
Generates diagnostic report to: experiments/analysis/m4_contradiction_report.json
"""
from __future__ import annotations

import sys
import time
from pathlib import Path
from typing import Any
import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.models.encoders import SBERTEncoder
from src.models.contradiction import (
    NLIModel, run_contradiction_for_claim, CONTRADICTION_DIR
)
from src.data.multifc_loader import load_multifc_split
from src.data.emergent_loader import load_emergent
from src.utils.data_io import load_npz, save_json, exists, load_json

ENCODED_DIR = Path("data/processed/encoded")
REPORT_PATH = Path("experiments/analysis/m4_contradiction_report.json")


def calc_stats_and_hist(arr: list[float], bins: int = 10, min_val: float = 0.0, max_val: float = 1.0) -> dict[str, Any]:
    if not arr:
        return {"count": 0, "mean": 0.0, "std": 0.0, "median": 0.0, "min": 0.0, "max": 0.0, "histogram": {}}
    a = np.array(arr, dtype=np.float64)
    counts, bin_edges = np.histogram(a, bins=bins, range=(min_val, max_val))
    hist = {}
    for i in range(len(counts)):
        bin_label = f"[{bin_edges[i]:.2f}, {bin_edges[i+1]:.2f})"
        hist[bin_label] = int(counts[i])
    
    return {
        "count": len(arr),
        "mean": round(float(np.mean(a)), 4),
        "std": round(float(np.std(a)), 4),
        "median": round(float(np.median(a)), 4),
        "min": round(float(np.min(a)), 4),
        "max": round(float(np.max(a)), 4),
        "q25": round(float(np.percentile(a, 25)), 4),
        "q75": round(float(np.percentile(a, 75)), 4),
        "histogram": hist,
    }


def run_all_m4():
    t0 = time.time()
    CONTRADICTION_DIR.mkdir(parents=True, exist_ok=True)

    print("Loading datasets for M4 batch execution...")
    pomt_dev = {c["claim_id"]: c for c in load_multifc_split("dev", portal="pomt", filter_ambiguous=True)}
    pomt_train = {c["claim_id"]: c for c in load_multifc_split("train", portal="pomt", filter_ambiguous=True)}
    emergent = {c["claim_id"]: c for c in load_emergent(filter_unknown=False)}
    all_meta = {**pomt_dev, **pomt_train, **emergent}

    encoded_files = sorted(list(ENCODED_DIR.glob("*.npz")))
    total_claims = len(encoded_files)
    print(f"Found {total_claims} encoded claim files to process.")

    # Initialize models
    print("Loading frozen SBERT and DeBERTa-v3-large NLI models...")
    sbert = SBERTEncoder()
    nli = NLIModel()

    results = []
    skipped_count = 0
    computed_count = 0

    print(f"Starting contradiction score computation for {total_claims} claims...")
    for idx, fpath in enumerate(encoded_files):
        cid = fpath.stem
        meta = all_meta.get(cid, {})
        articles = meta.get("articles", [])
        claim_text = meta.get("claim_text", "")

        enc_data = load_npz(fpath)
        e_hat_claim = enc_data["e_hat_claim"]

        out_path = CONTRADICTION_DIR / f"{cid}_contradiction.json"
        if exists(out_path):
            res = load_json(out_path)
            skipped_count += 1
        else:
            res = run_contradiction_for_claim(
                claim_id=cid,
                articles=articles,
                e_hat_claim=e_hat_claim,
                sbert_model=sbert,
                nli_model=nli,
                top_k=3,
                symmetrization="mean",
                batch_size=64,
                skip_if_exists=False,
            )
            computed_count += 1

        res["claim_text"] = claim_text
        res["dataset"] = meta.get("dataset", "multifc" if "pomt" in cid else "emergent")
        res["label"] = meta.get("label", -1)
        results.append(res)

        if (idx + 1) % 20 == 0 or (idx + 1) == total_claims:
            elapsed = time.time() - t0
            rate = (idx + 1) / elapsed if elapsed > 0 else 0
            print(f"[{idx+1}/{total_claims}] claims processed ({rate:.1f} claims/s, computed={computed_count}, cached={skipped_count})")

    total_time = time.time() - t0
    print(f"\nM4 Contradiction evaluation complete in {total_time:.2f}s ({total_claims/total_time:.2f} claims/s).")

    # Diagnostics
    all_kappas = [r["kappa_c"] for r in results]
    multi_art_kappas = [r["kappa_c"] for r in results if r["n"] >= 2]
    n1_count = sum(1 for r in results if r["n"] < 2)

    # MultiFC vs Emergent
    multifc_kappas = [r["kappa_c"] for r in results if r["dataset"] == "multifc" and r["n"] >= 2]
    emergent_kappas = [r["kappa_c"] for r in results if r["dataset"] == "emergent" and r["n"] >= 2]

    # Label-stratified kappa (True vs False)
    true_kappas = [r["kappa_c"] for r in results if r["label"] == 1 and r["n"] >= 2]
    false_kappas = [r["kappa_c"] for r in results if r["label"] == 0 and r["n"] >= 2]

    # Extreme cases
    multi_art_results = [r for r in results if r["n"] >= 2]
    multi_art_results.sort(key=lambda x: x["kappa_c"], reverse=True)
    top5_highest_contra = [
        {
            "claim_id": r["claim_id"],
            "dataset": r["dataset"],
            "label": r["label"],
            "n_articles": r["n"],
            "kappa_c": r["kappa_c"],
            "claim_text": r["claim_text"][:120],
        }
        for r in multi_art_results[:5]
    ]

    top5_lowest_contra = [
        {
            "claim_id": r["claim_id"],
            "dataset": r["dataset"],
            "label": r["label"],
            "n_articles": r["n"],
            "kappa_c": r["kappa_c"],
            "claim_text": r["claim_text"][:120],
        }
        for r in multi_art_results[-5:]
    ]

    # 5 Sample Claim Matrices for Heatmap/Inspection
    sample_claims_matrices = []
    # Pick 2 highest, 2 lowest, 1 moderate
    sample_candidates = [
        multi_art_results[0],
        multi_art_results[1],
        multi_art_results[len(multi_art_results)//2],
        multi_art_results[-2],
        multi_art_results[-1],
    ]
    for sc in sample_candidates:
        sample_claims_matrices.append({
            "claim_id": sc["claim_id"],
            "dataset": sc["dataset"],
            "label": sc["label"],
            "claim_text": sc["claim_text"][:120],
            "n_articles": sc["n"],
            "kappa_c": sc["kappa_c"],
            "K_sym_matrix": sc["K_sym"][:5],  # 5x5 submatrix for display
        })

    report = {
        "module": "M4: Contradiction Detection",
        "model": "cross-encoder/nli-deberta-v3-large",
        "total_claims_processed": total_claims,
        "n_less_than_2_claims": n1_count,
        "n_ge_2_claims": len(multi_art_kappas),
        "total_processing_time_sec": round(total_time, 2),
        "overall_kappa_stats": calc_stats_and_hist(all_kappas),
        "multi_article_kappa_stats": calc_stats_and_hist(multi_art_kappas),
        "multifc_multi_art_kappa_stats": calc_stats_and_hist(multifc_kappas),
        "emergent_multi_art_kappa_stats": calc_stats_and_hist(emergent_kappas),
        "true_claims_multi_art_kappa_stats": calc_stats_and_hist(true_kappas),
        "false_claims_multi_art_kappa_stats": calc_stats_and_hist(false_kappas),
        "top_5_highest_contradiction_claims": top5_highest_contra,
        "top_5_lowest_contradiction_claims": top5_lowest_contra,
        "sample_5_claims_contradiction_matrices": sample_claims_matrices,
    }

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    save_json(report, REPORT_PATH)
    print(f"M4 report saved to: {REPORT_PATH}")

    print("\n" + "=" * 80)
    print("MODULE M4: CONTRADICTION DETECTION SUMMARY")
    print("=" * 80)
    print(f"Total claims: {total_claims} (N >= 2: {len(multi_art_kappas)}, N < 2 (kappa=0): {n1_count})")
    print(f"Overall kappa_c: mean = {report['overall_kappa_stats']['mean']:.4f}, median = {report['overall_kappa_stats']['median']:.4f}, std = {report['overall_kappa_stats']['std']:.4f}")
    print(f"Multi-article (N >= 2) kappa_c: mean = {report['multi_article_kappa_stats']['mean']:.4f}, median = {report['multi_article_kappa_stats']['median']:.4f}, max = {report['multi_article_kappa_stats']['max']:.4f}")
    print(f"  MultiFC (N >= 2):  mean = {report['multifc_multi_art_kappa_stats']['mean']:.4f}, median = {report['multifc_multi_art_kappa_stats']['median']:.4f}")
    print(f"  Emergent (N >= 2): mean = {report['emergent_multi_art_kappa_stats']['mean']:.4f}, median = {report['emergent_multi_art_kappa_stats']['median']:.4f}")
    print(f"  True Claims kappa_c:  mean = {report['true_claims_multi_art_kappa_stats']['mean']:.4f}")
    print(f"  False Claims kappa_c: mean = {report['false_claims_multi_art_kappa_stats']['mean']:.4f}")
    print("=" * 80)

    return report


if __name__ == "__main__":
    run_all_m4()
