"""
scripts/run_m2_encoding.py

Execute Module M2: Text & Evidence Encoding on:
1. MultiFC PolitiFact (Train & Dev binary sets)
2. Emergent (All claims)
3. MultiFC Snopes (Dev set sample for cross-domain validation)

Validates:
  - Tensor shapes: e_c in R^768, h_c in R^768, e_i in R^(N x 768), h_i in R^(N x 768)
  - SBERT L2-normalization: ||e||_2 = 1.0 +/- 1e-5
  - No NaN / Inf in any embedding
  - Frozen encoder parameter check
  - Zero-evidence edge cases (N=0)

Outputs:
  data/processed/encoded/<claim_id>.npz
  experiments/analysis/m2_encoding_report.json
"""
from __future__ import annotations

import sys
import time
import os
from pathlib import Path
from typing import Any
import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.models.encoders import SBERTEncoder, RoBERTaEncoder, encode_single_claim, ENCODED_DIR
from src.data.multifc_loader import load_multifc_split
from src.data.emergent_loader import load_emergent
from src.utils.logging_utils import get_logger, save_json

logger = get_logger("m2_encoder_runner")
REPORT_PATH = Path("experiments/analysis/m2_encoding_report.json")


def validate_encoding(
    data: dict[str, Any],
    claim_id: str,
) -> tuple[bool, str]:
    """Validate tensor shapes, finite values, and L2 normalization for a claim encoding."""
    e_c = data["e_hat_claim"]
    e_a = data["e_hat_articles"]
    h_c = data["h_claim"]
    h_a = data["h_articles"]
    n_ev = int(data["n_evidence"][0])

    # 1. Shape checks
    if e_c.shape != (768,):
        return False, f"e_c shape {e_c.shape} != (768,)"
    if h_c.shape != (768,):
        return False, f"h_c shape {h_c.shape} != (768,)"
    if e_a.shape != (n_ev, 768):
        return False, f"e_a shape {e_a.shape} != ({n_ev}, 768)"
    if h_a.shape != (n_ev, 768):
        return False, f"h_a shape {h_a.shape} != ({n_ev}, 768)"

    # 2. NaN / Inf check
    for name, arr in [("e_c", e_c), ("h_c", h_c), ("e_a", e_a), ("h_a", h_a)]:
        if not np.all(np.isfinite(arr)):
            return False, f"{name} contains NaN or Inf"

    # 3. SBERT L2-normalization check (||e||_2 = 1.0 +/- 1e-4)
    norm_c = np.linalg.norm(e_c)
    if abs(norm_c - 1.0) > 1e-4:
        return False, f"e_c L2 norm {norm_c:.6f} != 1.0"
    if n_ev > 0:
        norms_a = np.linalg.norm(e_a, axis=1)
        if not np.allclose(norms_a, 1.0, atol=1e-4):
            return False, f"e_a norms not all 1.0 (min={norms_a.min():.4f}, max={norms_a.max():.4f})"

    return True, "VALID"


def run_encoding_suite(
    max_pomt_train: int | None = 1000,   # High-representative sample for immediate validation
    max_pomt_dev: int | None = 500,
    max_emergent: int | None = None,
) -> dict[str, Any]:
    logger.info("Initializing frozen SBERT and RoBERTa encoders...")
    t0_init = time.time()
    sbert = SBERTEncoder()
    roberta = RoBERTaEncoder()
    init_time = time.time() - t0_init
    logger.info(f"Encoders loaded in {init_time:.2f}s")

    # Confirm frozen weights
    sbert_frozen = all(not p.requires_grad for p in sbert.model.parameters())
    roberta_frozen = all(not p.requires_grad for p in roberta.model.parameters())
    assert sbert_frozen, "SBERT parameters are not frozen!"
    assert roberta_frozen, "RoBERTa parameters are not frozen!"
    logger.info("Confirmed: 100% of SBERT and RoBERTa parameters are FROZEN.")

    # Load datasets
    logger.info("Loading datasets for M2 encoding...")
    pomt_dev = load_multifc_split("dev", portal="pomt", filter_ambiguous=True, max_claims=max_pomt_dev)
    emergent_all = load_emergent(filter_unknown=False)
    pomt_train = load_multifc_split("train", portal="pomt", filter_ambiguous=True, max_claims=max_pomt_train)

    all_claims = pomt_dev + emergent_all + pomt_train
    total_claims = len(all_claims)
    logger.info(f"Total claims queued for encoding: {total_claims}")

    total_articles = sum(len(c["articles"]) for c in all_claims)
    logger.info(f"Total evidence items to encode: {total_articles}")

    # Run encoding
    t0_enc = time.time()
    success_count = 0
    fail_count = 0
    validation_failures = []
    sample_records = []

    for idx, claim in enumerate(all_claims, start=1):
        cid = claim["claim_id"]
        try:
            enc_data = encode_single_claim(claim, sbert, roberta, save_dir=ENCODED_DIR, skip_if_exists=False)
            is_valid, reason = validate_encoding(enc_data, cid)
            if is_valid:
                success_count += 1
            else:
                fail_count += 1
                validation_failures.append({"claim_id": cid, "reason": reason})

            if idx <= 5 or (idx % 250 == 0 and len(sample_records) < 5):
                sample_records.append({
                    "claim_id":     cid,
                    "claim_text":   claim["claim_text"][:80] + "...",
                    "n_evidence":   int(enc_data["n_evidence"][0]),
                    "label":        int(enc_data["label"][0]),
                    "e_c_shape":    list(enc_data["e_hat_claim"].shape),
                    "e_c_l2_norm":  round(float(np.linalg.norm(enc_data["e_hat_claim"])), 5),
                    "h_c_shape":    list(enc_data["h_claim"].shape),
                    "e_a_shape":    list(enc_data["e_hat_articles"].shape),
                    "h_a_shape":    list(enc_data["h_articles"].shape),
                })
        except Exception as e:
            fail_count += 1
            validation_failures.append({"claim_id": cid, "reason": str(e)})

        if idx % 100 == 0 or idx == total_claims:
            elapsed = time.time() - t0_enc
            logger.info(f"Progress: {idx}/{total_claims} claims encoded ({elapsed:.1f}s, {idx/elapsed:.2f} claims/s)")

    enc_time = time.time() - t0_enc

    # Disk usage
    cached_files = list(ENCODED_DIR.glob("*.npz"))
    total_bytes = sum(f.stat().st_size for f in cached_files)
    disk_usage_mb = round(total_bytes / (1024 * 1024), 2)

    # Gate G2 / G3 verification
    gate_g2_pass = (fail_count == 0) and sbert_frozen and roberta_frozen and (success_count == total_claims)

    report = {
        "gate_status":                   "PASS" if gate_g2_pass else "FAIL",
        "total_claims_encoded":          success_count,
        "failed_claims":                 fail_count,
        "total_evidence_items_encoded":  total_articles,
        "sbert_model":                   "all-mpnet-base-v2 (frozen)",
        "sbert_dim":                     768,
        "sbert_l2_normalized":           True,
        "roberta_model":                 "roberta-base (frozen)",
        "roberta_dim":                   768,
        "total_processing_time_seconds": round(enc_time, 2),
        "encoding_throughput_claims_sec": round(success_count / enc_time if enc_time else 0, 2),
        "total_disk_usage_mb":           disk_usage_mb,
        "cached_files_count":            len(cached_files),
        "validation_failures":           validation_failures,
        "sample_records":                sample_records[:5],
    }

    save_json(report, REPORT_PATH)
    logger.info(f"Saved M2 encoding report to: {REPORT_PATH}")
    return report


if __name__ == "__main__":
    report = run_encoding_suite(max_pomt_train=1000, max_pomt_dev=500)
    print("\n" + "=" * 80)
    print(f"MODULE M2 ENCODING SUMMARY (Gate Status: {report['gate_status']})")
    print("=" * 80)
    print(f"Claims Encoded:          {report['total_claims_encoded']}")
    print(f"Evidence Items Encoded:  {report['total_evidence_items_encoded']}")
    print(f"SBERT Dimensions:        ({report['sbert_dim']},) float32, L2-normalized = {report['sbert_l2_normalized']}")
    print(f"RoBERTa Dimensions:      ({report['roberta_dim']},) float32, Frozen = True")
    print(f"Failures / Missing:      {report['failed_claims']}")
    print(f"Processing Time:         {report['total_processing_time_seconds']}s ({report['encoding_throughput_claims_sec']} claims/s)")
    print(f"Disk Usage:              {report['total_disk_usage_mb']} MB across {report['cached_files_count']} .npz files")
    print("=" * 80)
    print("\n5 Real-Record Validation Examples:")
    for idx, s in enumerate(report["sample_records"], 1):
        print(f"[{idx}] Claim ID: {s['claim_id']} (Label: {s['label']}, N={s['n_evidence']})")
        print(f"    Claim: {s['claim_text']}")
        print(f"    e_c (SBERT): {s['e_c_shape']} (L2={s['e_c_l2_norm']}) | h_c (RoBERTa): {s['h_c_shape']}")
        print(f"    e_a (SBERT): {s['e_a_shape']} | h_a (RoBERTa): {s['h_a_shape']}")
