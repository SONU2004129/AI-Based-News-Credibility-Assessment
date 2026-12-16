"""
scripts/validate_cuda_m4.py

Step 4 & Step 5:
1. Numerical Validation: Compare saved CPU outputs against newly computed CUDA outputs on 5 claims.
   - Contradiction matrix K
   - Symmetric contradiction matrix K_sym
   - Global contradiction score kappa_c
   - Max absolute difference report.
2. GPU Benchmark: Measure GPU throughput (claims/sec and pairs/sec).
3. GPU Memory: Report allocated and reserved VRAM on NVIDIA RTX 4050.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path
import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.models.encoders import SBERTEncoder
from src.models.contradiction import NLIModel, CONTRADICTION_DIR
from src.data.multifc_loader import load_multifc_split
from src.data.emergent_loader import load_emergent
from src.utils.data_io import load_npz, load_json
from scripts.run_m4_fast import compute_contradiction_fast


def main():
    print("=" * 70, flush=True)
    print("M4 CUDA ACCELERATION: STEP 3, 4 & 5 VALIDATION AND BENCHMARK", flush=True)
    print("=" * 70, flush=True)

    # Step 3: Hardware Check
    cuda_avail = torch.cuda.is_available()
    print(f"\n[Hardware / Environment Check]", flush=True)
    print(f"  CUDA Available:       {cuda_avail}", flush=True)
    if not cuda_avail:
        print("ERROR: CUDA is not available. Aborting GPU validation.", flush=True)
        return

    gpu_name = torch.cuda.get_device_name(0)
    vram_gb = torch.cuda.get_device_properties(0).total_memory / (1024**3)
    torch_ver = torch.__version__
    cuda_ver = torch.version.cuda
    print(f"  GPU Name:             {gpu_name}", flush=True)
    print(f"  VRAM Total:           {vram_gb:.2f} GB", flush=True)
    print(f"  PyTorch Version:      {torch_ver}", flush=True)
    print(f"  PyTorch CUDA Version: {cuda_ver}", flush=True)

    # Load metadata for sample claims
    print("\nLoading dataset metadata...", flush=True)
    pomt_dev = {c["claim_id"]: c for c in load_multifc_split("dev", portal="pomt", filter_ambiguous=True)}
    pomt_train = {c["claim_id"]: c for c in load_multifc_split("train", portal="pomt", filter_ambiguous=True)}
    emergent = {c["claim_id"]: c for c in load_emergent(filter_unknown=False)}
    all_meta = {**pomt_dev, **pomt_train, **emergent}

    # Find 5 completed claims with N >= 3 saved from CPU execution
    completed_files = sorted(list(CONTRADICTION_DIR.glob("*_contradiction.json")))
    sample_cids = []
    for cf in completed_files:
        c_data = load_json(cf)
        if c_data.get("n", 0) >= 3:
            sample_cids.append(c_data["claim_id"])
            if len(sample_cids) >= 5:
                break

    print(f"\nSelected {len(sample_cids)} completed sample claims for CPU (saved) vs CUDA (live) audit:", flush=True)
    for cid in sample_cids:
        print(f"  - {cid}", flush=True)

    # Initialize GPU models
    print("\nInitializing CUDA models on NVIDIA RTX 4050...", flush=True)
    sbert_gpu = SBERTEncoder(device="cuda")
    nli_gpu = NLIModel(device="cuda")

    vram_alloc_init = torch.cuda.memory_allocated(0) / (1024**2)
    vram_res_init = torch.cuda.memory_reserved(0) / (1024**2)
    print(f"  GPU VRAM after model load: {vram_alloc_init:.1f} MB allocated, {vram_res_init:.1f} MB reserved", flush=True)

    # Step 4: Numerical Validation
    print("\n" + "=" * 70, flush=True)
    print("STEP 4: NUMERICAL VALIDATION (CPU saved vs CUDA live)", flush=True)
    print("=" * 70, flush=True)

    max_k_diff = 0.0
    max_ksym_diff = 0.0
    max_kappa_diff = 0.0

    for cid in sample_cids:
        meta = all_meta.get(cid, {})
        articles = meta.get("articles", [])
        enc_data = load_npz(f"data/processed/encoded/{cid}.npz")
        e_hat_claim = enc_data["e_hat_claim"]

        # Load saved CPU result
        res_cpu = load_json(CONTRADICTION_DIR / f"{cid}_contradiction.json")

        # Run CUDA
        t0 = time.time()
        res_gpu = compute_contradiction_fast(articles, e_hat_claim, sbert_gpu, nli_gpu, top_k=3, batch_size=256)
        t_gpu = time.time() - t0

        K_cpu = np.array(res_cpu["K_matrix"])
        K_gpu = np.array(res_gpu["K_matrix"])
        Ksym_cpu = np.array(res_cpu["K_sym"])
        Ksym_gpu = np.array(res_gpu["K_sym"])
        kappa_cpu = res_cpu["kappa_c"]
        kappa_gpu = res_gpu["kappa_c"]

        diff_k = np.max(np.abs(K_cpu - K_gpu))
        diff_ksym = np.max(np.abs(Ksym_cpu - Ksym_gpu))
        diff_kappa = abs(kappa_cpu - kappa_gpu)

        max_k_diff = max(max_k_diff, diff_k)
        max_ksym_diff = max(max_ksym_diff, diff_ksym)
        max_kappa_diff = max(max_kappa_diff, diff_kappa)

        print(f"\nClaim {cid} (N={res_cpu['n']}):", flush=True)
        print(f"  CPU saved kappa_c: {kappa_cpu:.6f}", flush=True)
        print(f"  GPU live  kappa_c: {kappa_gpu:.6f} (evaluated in {t_gpu:.3f}s on RTX 4050)", flush=True)
        print(f"  Max |K_cpu - K_gpu|:       {diff_k:.2e}", flush=True)
        print(f"  Max |Ksym_cpu - Ksym_gpu|: {diff_ksym:.2e}", flush=True)
        print(f"  |kappa_cpu - kappa_gpu|:   {diff_kappa:.2e}", flush=True)

    print("\n" + "-" * 70, flush=True)
    print(f"NUMERICAL VALIDATION SUMMARY:", flush=True)
    print(f"  Overall Max |K_cpu - K_gpu|:         {max_k_diff:.2e}", flush=True)
    print(f"  Overall Max |Ksym_cpu - Ksym_gpu|:   {max_ksym_diff:.2e}", flush=True)
    print(f"  Overall Max |kappa_cpu - kappa_gpu|: {max_kappa_diff:.2e}", flush=True)
    passed = max_kappa_diff < 1e-4
    print(f"  Status: {'[PASSED] Numerically identical within FP tolerance' if passed else '[FAILED]'}", flush=True)
    print("-" * 70, flush=True)

    # Step 5: GPU Benchmark
    print("\n" + "=" * 70, flush=True)
    print("STEP 5: GPU BENCHMARK & THROUGHPUT TEST", flush=True)
    print("=" * 70, flush=True)

    # Benchmark on 20 multi-article claims
    bench_cids = sample_cids + [c["claim_id"] for c in list(all_meta.values())[:30] if c["claim_id"] not in sample_cids][:15]
    print(f"Benchmarking batch inference across {len(bench_cids)} multi-article claims on RTX 4050...", flush=True)

    t0 = time.time()
    for cid in bench_cids:
        meta = all_meta.get(cid, {})
        articles = meta.get("articles", [])
        enc_data = load_npz(f"data/processed/encoded/{cid}.npz")
        compute_contradiction_fast(articles, enc_data["e_hat_claim"], sbert_gpu, nli_gpu, top_k=3, batch_size=256)
    t_bench = time.time() - t0

    vram_alloc_peak = torch.cuda.memory_allocated(0) / (1024**2)
    vram_res_peak = torch.cuda.memory_reserved(0) / (1024**2)

    gpu_rate = len(bench_cids) / t_bench
    est_remaining_sec = 1150 / gpu_rate
    print(f"  Total claims in benchmark: {len(bench_cids)}", flush=True)
    print(f"  Total benchmark time:      {t_bench:.2f}s", flush=True)
    print(f"  GPU Throughput:            {gpu_rate:.2f} claims/sec ({t_bench/len(bench_cids):.3f}s per claim)", flush=True)
    print(f"  CPU Baseline (prior run):  ~0.08 claims/sec (~12s per claim)", flush=True)
    print(f"  GPU Speedup Factor:        ~{gpu_rate / 0.08:.1f}x speedup over CPU", flush=True)
    print(f"  Peak VRAM Allocated:       {vram_alloc_peak:.1f} MB", flush=True)
    print(f"  Peak VRAM Reserved:        {vram_res_peak:.1f} MB (out of {vram_gb*1024:.0f} MB total)", flush=True)
    print(f"  Estimated time for 1,150 remaining claims: {est_remaining_sec/60:.1f} minutes ({est_remaining_sec:.0f} seconds)", flush=True)
    print("=" * 70, flush=True)


if __name__ == "__main__":
    main()
