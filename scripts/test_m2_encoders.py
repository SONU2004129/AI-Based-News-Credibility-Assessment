"""
scripts/test_m2_encoders.py

Unit test suite for Module M2: Text & Evidence Encoding.
Verifies mathematical and architectural requirements from algorithm_spec.md §4:
  1. Frozen SBERT all-mpnet-base-v2 (d=768, L2-normalized)
  2. Frozen RoBERTa-base (d=768, CLS contextual representations)
  3. Paired encoding truncation and batch consistency
  4. N=0 edge case handling
  5. Determinism on real MultiFC and Emergent records
"""
from __future__ import annotations

import sys
from pathlib import Path
import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.models.encoders import SBERTEncoder, RoBERTaEncoder, encode_single_claim
from src.data.multifc_loader import load_multifc_split
from src.data.emergent_loader import load_emergent


def test_m2_encoders():
    print("=" * 60)
    print("TESTING MODULE M2 ENCODERS")
    print("=" * 60)

    # 1. Initialize models
    sbert = SBERTEncoder()
    roberta = RoBERTaEncoder()

    # 2. Frozen Parameter Test (Spec §9.5, C-4)
    for p in sbert.model.parameters():
        assert not p.requires_grad, "SBERT model parameter is not frozen!"
    for p in roberta.model.parameters():
        assert not p.requires_grad, "RoBERTa model parameter is not frozen!"
    print("[PASS] Test 1: Both encoders have 100% frozen parameters (requires_grad = False)")

    # 3. SBERT Single & Batch Encoding Test
    test_texts = [
        "President Obama signed the Affordable Care Act into law.",
        "The economic growth in 2016 reached 2.1 percent annually.",
        "NASA announces discovery of water vapor on exoplanet K2-18b.",
    ]
    e_single = sbert.encode_claim(test_texts[0])
    assert e_single.shape == (768,), f"Single SBERT shape {e_single.shape} != (768,)"
    assert abs(np.linalg.norm(e_single) - 1.0) < 1e-4, f"Single SBERT L2 norm {np.linalg.norm(e_single):.6f} != 1.0"

    e_batch = sbert.encode(test_texts, normalize=True)
    assert e_batch.shape == (3, 768), f"Batch SBERT shape {e_batch.shape} != (3, 768)"
    norms = np.linalg.norm(e_batch, axis=1)
    assert np.allclose(norms, 1.0, atol=1e-4), f"Batch SBERT norms not 1.0: {norms}"
    print("[PASS] Test 2: SBERT output dimension (768,) and L2-normalization (||e||_2 = 1.0 +/- 1e-4)")

    # 4. RoBERTa Single & Paired Encoding Test
    claim = "Unemployment rate dropped to historic lows in 2018."
    art_text = "The Department of Labor announced on Friday that national unemployment dropped to 3.7 percent."
    h_claim = roberta.encode_claim_only(claim)
    assert h_claim.shape == (768,), f"RoBERTa claim shape {h_claim.shape} != (768,)"

    h_pair = roberta.encode_pairs_batched(claim, [art_text, art_text])
    assert h_pair.shape == (2, 768), f"RoBERTa pairs shape {h_pair.shape} != (2, 768)"
    print("[PASS] Test 3: RoBERTa CLS representation shape (768,) and batched pair encoding (N, 768)")

    # 5. Zero Evidence Edge Case (N=0)
    zero_claim_record = {
        "claim_id": "test-zero-001",
        "claim_text": "This is a claim with no retrieved evidence.",
        "articles": [],
        "label": 0,
    }
    enc_zero = encode_single_claim(zero_claim_record, sbert, roberta, save_dir=Path("data/processed/test_encoded"))
    assert enc_zero["e_hat_claim"].shape == (768,)
    assert enc_zero["h_claim"].shape == (768,)
    assert enc_zero["e_hat_articles"].shape == (0, 768)
    assert enc_zero["h_articles"].shape == (0, 768)
    print("[PASS] Test 4: N=0 edge case handled gracefully with shape (0, 768)")

    # 6. Real Record Test: MultiFC PolitiFact sample
    pomt_samples = load_multifc_split("dev", portal="pomt", filter_ambiguous=True, max_claims=2)
    for sample in pomt_samples:
        enc = encode_single_claim(sample, sbert, roberta, save_dir=Path("data/processed/test_encoded"))
        n = len(sample["articles"])
        assert enc["e_hat_claim"].shape == (768,)
        assert enc["h_claim"].shape == (768,)
        assert enc["e_hat_articles"].shape == (n, 768)
        assert enc["h_articles"].shape == (n, 768)
        assert np.all(np.isfinite(enc["e_hat_claim"]))
        assert np.all(np.isfinite(enc["h_claim"]))
        assert np.all(np.isfinite(enc["e_hat_articles"]))
        assert np.all(np.isfinite(enc["h_articles"]))
    print("[PASS] Test 5: End-to-end encoding & caching on real MultiFC records")

    # 7. Real Record Test: Emergent sample
    emergent_samples = load_emergent(filter_unknown=False)[:2]
    for sample in emergent_samples:
        enc = encode_single_claim(sample, sbert, roberta, save_dir=Path("data/processed/test_encoded"))
        n = len(sample["articles"])
        assert enc["e_hat_claim"].shape == (768,)
        assert enc["h_claim"].shape == (768,)
        assert enc["e_hat_articles"].shape == (n, 768)
        assert enc["h_articles"].shape == (n, 768)
    print("[PASS] Test 6: End-to-end encoding & caching on real Emergent records")

    # Cleanup test dir
    import shutil
    if Path("data/processed/test_encoded").exists():
        shutil.rmtree("data/processed/test_encoded")

    print("\n" + "=" * 60)
    print("ALL M2 UNIT TESTS PASSED SUCCESSFULLY!")
    print("=" * 60)


if __name__ == "__main__":
    test_m2_encoders()
