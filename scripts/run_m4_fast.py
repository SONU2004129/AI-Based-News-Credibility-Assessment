"""
scripts/run_m4_fast.py

High-performance, batch-optimized runner for Module M4 Contradiction Detection.
Optimizations:
  1. Single-pass claim-level SBERT sentence extraction across all articles
  2. Self-pair elimination (sigma == rho trivially has P(contra) = 0.0)
  3. Unique sentence pair deduplication across all article pairs
  4. Batched NLI inference with dynamic sequence length (max_length=128)
  5. torch.inference_mode() with optimal multi-threading
  6. Per-claim JSON caching & automatic final diagnostic report generation
"""
from __future__ import annotations

import os
import sys
import time
from pathlib import Path
import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).parent.parent))

num_threads = min(8, os.cpu_count() or 4)
torch.set_num_threads(num_threads)

from src.models.encoders import SBERTEncoder
from src.models.contradiction import (
    NLIModel, _split_sentences, CONTRADICTION_DIR, NLI_SENTENCES
)
from src.data.multifc_loader import load_multifc_split
from src.data.emergent_loader import load_emergent
from src.utils.data_io import load_npz, save_json, load_json, exists
from scripts.run_m4_contradiction import calc_stats_and_hist

ENCODED_DIR = Path("data/processed/encoded")
REPORT_PATH = Path("experiments/analysis/m4_contradiction_report.json")


def compute_contradiction_fast(
    articles: list[dict],
    e_hat_claim: np.ndarray,
    sbert_model: SBERTEncoder,
    nli_model: NLIModel,
    top_k: int = NLI_SENTENCES,
    batch_size: int = 128,
) -> dict:
    n = len(articles)
    if n < 2:
        return {
            "K_matrix": [[0.0] * n for _ in range(n)] if n else [],
            "K_sym":    [[0.0] * n for _ in range(n)] if n else [],
            "kappa_c":  0.0,
            "n":        n,
        }

    # Step 1: Collect all candidate sentences from all articles
    art_sent_lists = [_split_sentences(art.get("text", "")) for art in articles]
    all_raw_sents = []
    sent_slices = []
    start_idx = 0
    for s_list in art_sent_lists:
        all_raw_sents.extend(s_list)
        sent_slices.append((start_idx, start_idx + len(s_list)))
        start_idx += len(s_list)

    if not all_raw_sents:
        return {
            "K_matrix": [[0.0] * n for _ in range(n)],
            "K_sym":    [[0.0] * n for _ in range(n)],
            "kappa_c":  0.0,
            "n":        n,
        }

    # Single batched SBERT encode for all sentences in this claim
    all_sent_embs = sbert_model.encode(all_raw_sents, normalize=True, batch_size=128)
    sims = np.dot(all_sent_embs, e_hat_claim)

    # Select top-k per article
    all_sentences = []
    for (s_start, s_end), s_list in zip(sent_slices, art_sent_lists):
        if not s_list:
            all_sentences.append([])
        elif len(s_list) <= top_k:
            all_sentences.append(s_list)
        else:
            art_sims = sims[s_start:s_end]
            top_indices = np.argsort(art_sims)[::-1][:top_k]
            all_sentences.append([s_list[i] for i in sorted(top_indices)])

    # Step 2: Build unique (premise, hypothesis) pairs
    pair_to_val = {}
    pair_meta = []  # List of ((i, j), (sigma, rho))
    unique_pairs = []
    seen = set()

    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            s_i = all_sentences[i]
            s_j = all_sentences[j]
            if not s_i or not s_j:
                continue
            for sigma in s_i:
                for rho in s_j:
                    pair_meta.append(((i, j), (sigma, rho)))
                    if sigma == rho:
                        pair_to_val[(sigma, rho)] = 0.0  # Identical sentence cannot contradict itself
                    elif (sigma, rho) not in seen:
                        seen.add((sigma, rho))
                        unique_pairs.append((sigma, rho))

    # Step 3: Run batched NLI inference over unique non-identical pairs
    if unique_pairs:
        contra_scores = nli_model.predict_batch_contradiction(unique_pairs, batch_size=batch_size)
        for p, score in zip(unique_pairs, contra_scores):
            pair_to_val[p] = score

    # Step 4: Populate K matrix
    K = np.zeros((n, n), dtype=np.float32)
    for (i, j), (sigma, rho) in pair_meta:
        score = pair_to_val.get((sigma, rho), 0.0)
        if score > K[i, j]:
            K[i, j] = score

    # Step 5: Symmetrize (mean)
    K_sym = (K + K.T) / 2.0

    # Step 6: Global contradiction score
    upper_vals = [K_sym[i, j] for i in range(n) for j in range(i + 1, n)]
    kappa_c = float(np.mean(upper_vals)) if upper_vals else 0.0

    return {
        "K_matrix": K.tolist(),
        "K_sym":    K_sym.tolist(),
        "kappa_c":  round(kappa_c, 6),
        "n":        n,
    }


def main():
    t_start = time.time()
    CONTRADICTION_DIR.mkdir(parents=True, exist_ok=True)

    print("Loading metadata...", flush=True)
    pomt_dev = {c["claim_id"]: c for c in load_multifc_split("dev", portal="pomt", filter_ambiguous=True)}
    pomt_train = {c["claim_id"]: c for c in load_multifc_split("train", portal="pomt", filter_ambiguous=True)}
    emergent = {c["claim_id"]: c for c in load_emergent(filter_unknown=False)}
    all_meta = {**pomt_dev, **pomt_train, **emergent}

    encoded_files = sorted(list(ENCODED_DIR.glob("*.npz")))
    total_claims = len(encoded_files)
    print(f"Total claims: {total_claims}. Initializing frozen SBERT and DeBERTa-v3-large...", flush=True)

    sbert = SBERTEncoder()
    nli = NLIModel()

    all_results = []
    skipped = 0
    computed = 0
    t_loop = time.time()

    print("Starting processing...", flush=True)
    for idx, fpath in enumerate(encoded_files):
        cid = fpath.stem
        out_path = CONTRADICTION_DIR / f"{cid}_contradiction.json"
        meta = all_meta.get(cid, {})

        if exists(out_path):
            res = load_json(out_path)
            skipped += 1
        else:
            enc_data = load_npz(fpath)
            e_hat_claim = enc_data["e_hat_claim"]
            articles = meta.get("articles", [])
            res = compute_contradiction_fast(
                articles=articles,
                e_hat_claim=e_hat_claim,
                sbert_model=sbert,
                nli_model=nli,
                top_k=3,
                batch_size=64,
            )
            res["claim_id"] = cid
            res["symmetrization"] = "mean"
            save_json(res, out_path)
            computed += 1
            if torch.cuda.is_available() and computed % 5 == 0:
                torch.cuda.empty_cache()

        res["claim_text"] = meta.get("claim_text", "")
        res["dataset"] = meta.get("dataset", "multifc" if "pomt" in cid else "emergent")
        res["label"] = meta.get("label", -1)
        all_results.append(res)

        if (idx + 1) % 10 == 0 or (idx + 1) == total_claims:
            elapsed = time.time() - t_loop
            rate = (idx + 1) / elapsed if elapsed > 0 else 0
            print(f"[{idx+1}/{total_claims}] processed ({rate:.2f} claims/s, computed={computed}, cached={skipped})", flush=True)

    # Generate full diagnostics report
    print("\nGenerating final diagnostic report...", flush=True)
    all_kappas = [r["kappa_c"] for r in all_results]
    multi_art_kappas = [r["kappa_c"] for r in all_results if r["n"] >= 2]
    n1_count = sum(1 for r in all_results if r["n"] < 2)

    multifc_kappas = [r["kappa_c"] for r in all_results if r["dataset"] == "multifc" and r["n"] >= 2]
    emergent_kappas = [r["kappa_c"] for r in all_results if r["dataset"] == "emergent" and r["n"] >= 2]

    true_kappas = [r["kappa_c"] for r in all_results if r["label"] == 1 and r["n"] >= 2]
    false_kappas = [r["kappa_c"] for r in all_results if r["label"] == 0 and r["n"] >= 2]

    multi_art_results = [r for r in all_results if r["n"] >= 2]
    multi_art_results.sort(key=lambda x: x["kappa_c"], reverse=True)

    top5_highest = [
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

    top5_lowest = [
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

    sample_candidates = [
        multi_art_results[0],
        multi_art_results[1],
        multi_art_results[len(multi_art_results)//2],
        multi_art_results[-2],
        multi_art_results[-1],
    ]
    sample_matrices = [
        {
            "claim_id": sc["claim_id"],
            "dataset": sc["dataset"],
            "label": sc["label"],
            "claim_text": sc["claim_text"][:120],
            "n_articles": sc["n"],
            "kappa_c": sc["kappa_c"],
            "K_sym_matrix": sc["K_sym"][:5],
        }
        for sc in sample_candidates
    ]

    report = {
        "module": "M4: Contradiction Detection",
        "model": "cross-encoder/nli-deberta-v3-large",
        "total_claims_processed": total_claims,
        "n_less_than_2_claims": n1_count,
        "n_ge_2_claims": len(multi_art_kappas),
        "total_processing_time_sec": round(time.time() - t_start, 2),
        "overall_kappa_stats": calc_stats_and_hist(all_kappas),
        "multi_article_kappa_stats": calc_stats_and_hist(multi_art_kappas),
        "multifc_multi_art_kappa_stats": calc_stats_and_hist(multifc_kappas),
        "emergent_multi_art_kappa_stats": calc_stats_and_hist(emergent_kappas),
        "true_claims_multi_art_kappa_stats": calc_stats_and_hist(true_kappas),
        "false_claims_multi_art_kappa_stats": calc_stats_and_hist(false_kappas),
        "top_5_highest_contradiction_claims": top5_highest,
        "top_5_lowest_contradiction_claims": top5_lowest,
        "sample_5_claims_contradiction_matrices": sample_matrices,
    }

    save_json(report, REPORT_PATH)
    print(f"\nM4 Contradiction Report successfully saved to: {REPORT_PATH}", flush=True)
    return report


if __name__ == "__main__":
    main()
