"""
scripts/run_m4_parallel.py

High-performance parallel runner for Module M4 Contradiction Detection.
Uses 6 worker processes to utilize all 12 CPU cores efficiently.

Each worker independently processes a shard of claims and caches
the symmetric contradiction matrix and kappa_c to:
  data/processed/contradiction/<claim_id>_contradiction.json

When all workers complete, generates the final diagnostic report:
  experiments/analysis/m4_contradiction_report.json
"""
from __future__ import annotations

import multiprocessing as mp
import os
import sys
import time
from pathlib import Path
import torch

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.models.encoders import SBERTEncoder
from src.models.contradiction import (
    NLIModel, run_contradiction_for_claim, CONTRADICTION_DIR
)
from src.data.multifc_loader import load_multifc_split
from src.data.emergent_loader import load_emergent
from src.utils.data_io import load_npz, exists, save_json, load_json
from scripts.run_m4_contradiction import run_all_m4

ENCODED_DIR = Path("data/processed/encoded")
NUM_WORKERS = 6  # 6 workers x 2 threads = 12 CPU cores


def worker_fn(worker_id: int, claim_ids: list[str]):
    # Set PyTorch threads per worker
    torch.set_num_threads(2)

    # Load dataset metadata in worker
    pomt_dev = {c["claim_id"]: c for c in load_multifc_split("dev", portal="pomt", filter_ambiguous=True)}
    pomt_train = {c["claim_id"]: c for c in load_multifc_split("train", portal="pomt", filter_ambiguous=True)}
    emergent = {c["claim_id"]: c for c in load_emergent(filter_unknown=False)}
    all_meta = {**pomt_dev, **pomt_train, **emergent}

    # Initialize models per worker
    sbert = SBERTEncoder()
    nli = NLIModel()

    total = len(claim_ids)
    computed = 0
    skipped = 0
    t0 = time.time()

    for idx, cid in enumerate(claim_ids):
        out_path = CONTRADICTION_DIR / f"{cid}_contradiction.json"
        if exists(out_path):
            skipped += 1
            continue

        fpath = ENCODED_DIR / f"{cid}.npz"
        if not exists(fpath):
            continue

        enc_data = load_npz(fpath)
        e_hat_claim = enc_data["e_hat_claim"]
        meta = all_meta.get(cid, {})
        articles = meta.get("articles", [])

        run_contradiction_for_claim(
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
        computed += 1

        if (idx + 1) % 20 == 0 or (idx + 1) == total:
            elapsed = time.time() - t0
            rate = (idx + 1) / elapsed if elapsed > 0 else 0
            print(f"[Worker {worker_id}] [{idx+1}/{total}] (rate: {rate:.2f} cl/s, computed: {computed}, cached: {skipped})")

    print(f"[Worker {worker_id}] FINISHED {total} claims in {time.time()-t0:.1f}s.")


def main():
    CONTRADICTION_DIR.mkdir(parents=True, exist_ok=True)
    encoded_files = sorted(list(ENCODED_DIR.glob("*.npz")))
    all_claim_ids = [f.stem for f in encoded_files]
    total_claims = len(all_claim_ids)
    print(f"Total claims to process: {total_claims} across {NUM_WORKERS} workers.")

    # Shard claim IDs across workers
    shards = [all_claim_ids[i::NUM_WORKERS] for i in range(NUM_WORKERS)]

    processes = []
    t_start = time.time()

    for w_id in range(NUM_WORKERS):
        p = mp.Process(target=worker_fn, args=(w_id, shards[w_id]))
        p.start()
        processes.append(p)

    for p in processes:
        p.join()

    print(f"\nAll {NUM_WORKERS} workers completed in {time.time() - t_start:.1f}s.")
    print("Generating comprehensive M4 diagnostics report...")
    run_all_m4()


if __name__ == "__main__":
    mp.freeze_support()
    main()
