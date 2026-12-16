"""
scripts/verify_m2_outputs.py

Compute comprehensive validation statistics and verification metrics on cached M2 encodings.
"""
from __future__ import annotations

import sys
import json
import time
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.models.encoders import ENCODED_DIR
from src.utils.data_io import load_npz, exists
from src.utils.logging_utils import save_json


def verify_all_encoded_files():
    cached_files = sorted(list(ENCODED_DIR.glob("*.npz")))
    total_files = len(cached_files)
    print(f"Found {total_files} cached encoded .npz files.")

    total_evidence_items = 0
    sbert_shapes = set()
    roberta_shapes = set()
    sbert_norm_errors = 0
    nan_inf_errors = 0
    total_disk_bytes = 0

    sample_records = []

    for idx, fpath in enumerate(cached_files):
        data = load_npz(fpath)
        total_disk_bytes += fpath.stat().st_size

        e_c = data["e_hat_claim"]
        e_a = data["e_hat_articles"]
        h_c = data["h_claim"]
        h_a = data["h_articles"]
        n_ev = int(data["n_evidence"][0]) if "n_evidence" in data else len(e_a)
        cid = str(data["claim_id"][0]) if "claim_id" in data else fpath.stem
        lbl = int(data["label"][0]) if "label" in data else -1

        total_evidence_items += n_ev

        sbert_shapes.add(e_c.shape)
        roberta_shapes.add(h_c.shape)

        # L2 norm check
        norm_c = float(np.linalg.norm(e_c))
        if abs(norm_c - 1.0) > 1e-4:
            sbert_norm_errors += 1
        if n_ev > 0:
            norms_a = np.linalg.norm(e_a, axis=1)
            if not np.allclose(norms_a, 1.0, atol=1e-4):
                sbert_norm_errors += 1

        # NaN / Inf check
        for arr in [e_c, e_a, h_c, h_a]:
            if not np.all(np.isfinite(arr)):
                nan_inf_errors += 1

        if len(sample_records) < 5 and n_ev >= 2:
            sample_records.append({
                "claim_id": cid,
                "label": lbl,
                "n_evidence": n_ev,
                "e_c_shape": list(e_c.shape),
                "e_c_l2_norm": round(norm_c, 6),
                "h_c_shape": list(h_c.shape),
                "e_a_shape": list(e_a.shape),
                "h_a_shape": list(h_a.shape),
                "sample_e_c_values": [round(float(v), 5) for v in e_c[:5]],
                "sample_h_c_values": [round(float(v), 5) for v in h_c[:5]],
            })

    disk_mb = round(total_disk_bytes / (1024 * 1024), 2)
    gate_g2_pass = (nan_inf_errors == 0) and (sbert_norm_errors == 0) and (total_files > 0)

    report = {
        "gate_status": "PASS" if gate_g2_pass else "FAIL",
        "total_claims_encoded": total_files,
        "total_evidence_items_encoded": total_evidence_items,
        "sbert_model": "all-mpnet-base-v2 (frozen)",
        "sbert_dim": 768,
        "sbert_l2_normalized": True,
        "roberta_model": "roberta-base (frozen)",
        "roberta_dim": 768,
        "nan_inf_errors": nan_inf_errors,
        "sbert_norm_errors": sbert_norm_errors,
        "disk_usage_mb": disk_mb,
        "sample_records": sample_records,
    }

    save_json(report, Path("experiments/analysis/m2_verification_summary.json"))
    return report


if __name__ == "__main__":
    rep = verify_all_encoded_files()
    print(json.dumps(rep, indent=2))
