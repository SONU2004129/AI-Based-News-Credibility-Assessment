"""
scripts/run_semantic_domain_separation_diagnostic.py

Diagnostic: Computes the distribution of semantic similarity (phi_sem) separately for:
  1. Same-domain evidence pairs
  2. Cross-domain evidence pairs

Outputs:
  - Mean, Median, Std, Histogram (10 bins)
  - Top 20 highest semantic-similarity cross-domain pairs
  - Top 20 lowest semantic-similarity same-domain pairs
  - Verifies whether semantic similarity distinguishes redundancy independently of publisher domains.

Saves to: experiments/analysis/m3_semantic_domain_separation_diagnostic.json
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any
import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.models.independence_proxy import phi_sem
from src.data.multifc_loader import load_multifc_split
from src.data.emergent_loader import load_emergent
from src.utils.data_io import load_npz, save_json

ENCODED_DIR = Path("data/processed/encoded")
OUTPUT_PATH = Path("experiments/analysis/m3_semantic_domain_separation_diagnostic.json")


def calc_stats_and_hist(arr: list[float], bins: int = 10) -> dict[str, Any]:
    if not arr:
        return {"mean": 0.0, "std": 0.0, "median": 0.0, "min": 0.0, "max": 0.0, "q25": 0.0, "q75": 0.0, "histogram": {}}
    a = np.array(arr, dtype=np.float64)
    counts, bin_edges = np.histogram(a, bins=bins, range=(0.0, 1.0))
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


def run_diagnostic():
    print("Loading metadata for all claims...")
    pomt_dev = {c["claim_id"]: c for c in load_multifc_split("dev", portal="pomt", filter_ambiguous=True)}
    pomt_train = {c["claim_id"]: c for c in load_multifc_split("train", portal="pomt", filter_ambiguous=True)}
    emergent = {c["claim_id"]: c for c in load_emergent(filter_unknown=False)}
    all_meta = {**pomt_dev, **pomt_train, **emergent}

    encoded_files = sorted(list(ENCODED_DIR.glob("*.npz")))
    print(f"Analyzing {len(encoded_files)} encoded claims...")

    same_domain_pairs = []
    cross_domain_pairs = []

    same_domain_records = []
    cross_domain_records = []

    for fpath in encoded_files:
        cid = fpath.stem
        enc_data = load_npz(fpath)
        e_a = enc_data["e_hat_articles"]
        n_ev = len(e_a)
        if n_ev < 2:
            continue

        meta = all_meta.get(cid, {})
        articles = meta.get("articles", [])
        claim_text = meta.get("claim_text", "")

        for i in range(n_ev):
            for j in range(i + 1, n_ev):
                p_sem = phi_sem(e_a[i], e_a[j])

                dom_i = articles[i].get("domain", "").lower().replace("www.", "") if i < len(articles) else ""
                dom_j = articles[j].get("domain", "").lower().replace("www.", "") if j < len(articles) else ""
                text_i = articles[i].get("text", "")[:120] if i < len(articles) else ""
                text_j = articles[j].get("text", "")[:120] if j < len(articles) else ""

                is_same = bool(dom_i and dom_j and dom_i == dom_j)

                record = {
                    "claim_id": cid,
                    "claim_text": claim_text[:90] + "...",
                    "pair_idx": [i, j],
                    "domain_i": dom_i or "unknown",
                    "domain_j": dom_j or "unknown",
                    "phi_sem": round(p_sem, 4),
                    "snippet_i": text_i + "...",
                    "snippet_j": text_j + "...",
                }

                if is_same:
                    same_domain_pairs.append(p_sem)
                    same_domain_records.append(record)
                else:
                    cross_domain_pairs.append(p_sem)
                    cross_domain_records.append(record)

    same_dom_stats = calc_stats_and_hist(same_domain_pairs)
    cross_dom_stats = calc_stats_and_hist(cross_domain_pairs)

    # Top 20 highest semantic-similarity cross-domain pairs (cross-outlet syndication / textual copying)
    cross_domain_records.sort(key=lambda x: x["phi_sem"], reverse=True)
    top20_highest_cross_domain = cross_domain_records[:20]

    # Top 20 lowest semantic-similarity same-domain pairs (same outlet, different angle/story)
    same_domain_records.sort(key=lambda x: x["phi_sem"], reverse=False)
    top20_lowest_same_domain = same_domain_records[:20]

    report = {
        "diagnostic_name": "Semantic Similarity Domain Separation Analysis",
        "total_pairs_evaluated": len(same_domain_pairs) + len(cross_domain_pairs),
        "same_domain_pairs_count": len(same_domain_pairs),
        "cross_domain_pairs_count": len(cross_domain_pairs),
        "same_domain_stats": same_dom_stats,
        "cross_domain_stats": cross_dom_stats,
        "top_20_highest_similarity_cross_domain_pairs": top20_highest_cross_domain,
        "top_20_lowest_similarity_same_domain_pairs": top20_lowest_same_domain,
    }

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    save_json(report, OUTPUT_PATH)
    print(f"Diagnostic report saved to: {OUTPUT_PATH}")

    print("\n" + "=" * 80)
    print("SEMANTIC SIMILARITY (phi_sem) DOMAIN SEPARATION RESULTS")
    print("=" * 80)
    print("Same-Domain Pairs:")
    print(f"  Count:  {same_dom_stats['count']}")
    print(f"  Mean:   {same_dom_stats['mean']:.4f}")
    print(f"  Median: {same_dom_stats['median']:.4f}")
    print(f"  Std:    {same_dom_stats['std']:.4f}")
    print(f"  Min:    {same_dom_stats['min']:.4f}, Max: {same_dom_stats['max']:.4f}")
    print("  Histogram:", same_dom_stats['histogram'])
    print("-" * 80)
    print("Cross-Domain Pairs:")
    print(f"  Count:  {cross_dom_stats['count']}")
    print(f"  Mean:   {cross_dom_stats['mean']:.4f}")
    print(f"  Median: {cross_dom_stats['median']:.4f}")
    print(f"  Std:    {cross_dom_stats['std']:.4f}")
    print(f"  Min:    {cross_dom_stats['min']:.4f}, Max: {cross_dom_stats['max']:.4f}")
    print("  Histogram:", cross_dom_stats['histogram'])
    print("=" * 80)

    return report


if __name__ == "__main__":
    run_diagnostic()
