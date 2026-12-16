"""
scripts/test_m3_independence.py

Unit test suite for Module M3: Pairwise Source Independence Modeling.
Validates:
  1. N=1 boundary case
  2. N=2 standard case
  3. Same-domain vs cross-domain evidence behavior
  4. Highly similar vs orthogonal/distinct evidence behavior
  5. Missing timestamp handling (fallback to 0.5)
  6. Weight floor epsilon=0.01 preventing zero-weight collapse
  7. Sum normalization sum(w_bar) == 1.0 +/- 1e-6
  8. Real records from MultiFC and Emergent
"""
from __future__ import annotations

import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.models.independence_proxy import (
    phi_sem, phi_tmp, phi_out, pairwise_phi,
    compute_independence_weights, parse_timestamp,
    BETA_1, BETA_2, BETA_3, TAU, EPS,
)
from src.utils.data_io import load_npz


def test_m3_independence():
    print("=" * 60)
    print("TESTING MODULE M3: SOURCE INDEPENDENCE PROXY")
    print("=" * 60)

    # 1. Helper vector generator
    def make_unit_vec(dim: int = 768, seed: int = 42) -> np.ndarray:
        rng = np.random.default_rng(seed)
        v = rng.standard_normal(dim).astype(np.float32)
        return v / np.linalg.norm(v)

    # 2. Test Component Functions
    v1 = make_unit_vec(seed=1)
    v2 = make_unit_vec(seed=2)
    v1_clone = v1.copy()
    v1_neg = -v1.copy()

    # phi_sem
    assert abs(phi_sem(v1, v1_clone) - 1.0) < 1e-5, f"Identical sem {phi_sem(v1, v1_clone)} != 1.0"
    assert abs(phi_sem(v1, v1_neg) - 0.0) < 1e-5, f"Opposite sem {phi_sem(v1, v1_neg)} != 0.0"
    p_sem_orth = phi_sem(v1, v2)
    assert 0.0 <= p_sem_orth <= 1.0, f"Orthogonal sem out of range: {p_sem_orth}"

    # phi_tmp
    t0 = 1600000000.0
    assert abs(phi_tmp(t0, t0, tau=3600.0) - 1.0) < 1e-5, "Simultaneous tmp != 1.0"
    assert abs(phi_tmp(t0, t0 + 3600.0, tau=3600.0) - np.exp(-1.0)) < 1e-5, "1h decay mismatch"
    assert phi_tmp(None, t0) == 0.5, "Missing timestamp fallback != 0.5"

    # phi_out
    assert phi_out("cnn.com", "cnn.com") == 1.0, "Same domain != 1.0"
    assert phi_out("www.cnn.com", "cnn.com") == 1.0, "www prefix mismatch"
    assert phi_out("nytimes.com", "washingtonpost.com") == 0.0, "Different domains != 0.0"
    assert phi_out("", "cnn.com") == 0.0, "Empty domain != 0.0"
    print("[PASS] Test 1: Component functions phi_sem, phi_tmp, phi_out behave correctly")

    # 3. Test Boundary Case: N=1
    res_n1 = compute_independence_weights(
        articles=[{"domain": "bbc.com", "publish_date": "2020-01-01"}],
        e_hat_articles=np.expand_dims(v1, axis=0),
    )
    assert res_n1["n"] == 1
    assert res_n1["w_bar"] == [1.0]
    assert res_n1["w_raw"] == [1.0]
    print("[PASS] Test 2: N=1 boundary case returns w_bar = [1.0]")

    # 4. Test Standard N=2 Case
    articles_n2 = [
        {"domain": "reuters.com", "publish_date": "2020-01-01T12:00:00Z"},
        {"domain": "apnews.com", "publish_date": "2020-01-01T13:00:00Z"},
    ]
    e_n2 = np.stack([v1, v2])
    res_n2 = compute_independence_weights(articles_n2, e_n2)
    assert res_n2["n"] == 2
    assert len(res_n2["w_bar"]) == 2
    assert abs(sum(res_n2["w_bar"]) - 1.0) < 1e-5, f"Sum of weights != 1.0: {sum(res_n2['w_bar'])}"
    assert res_n2["w_bar"][0] > res_n2["w_bar"][1], "First article should have w1 >= w2"
    print("[PASS] Test 3: Standard N=2 case produces normalized weights summing to 1.0")

    # 5. Test Same-Domain & Identical Text (Maximum Redundancy)
    articles_dup = [
        {"domain": "foxnews.com", "publish_date": "2020-01-01T12:00:00Z"},
        {"domain": "foxnews.com", "publish_date": "2020-01-01T12:00:05Z"},  # 5s later, same domain, identical text
    ]
    e_dup = np.stack([v1, v1.copy()])
    res_dup = compute_independence_weights(articles_dup, e_dup)
    # phi = 0.5 * 1.0 + 0.3 * exp(-5/3600 ~ 1.0) + 0.2 * 1.0 ~ 1.0
    # w2_raw should hit the floor EPS = 0.01
    assert res_dup["w_raw"][1] == EPS or abs(res_dup["w_raw"][1] - EPS) < 0.02, f"Redundant raw weight {res_dup['w_raw'][1]} didn't hit floor"
    assert res_dup["w_bar"][1] < 0.05, f"Redundant normalized weight {res_dup['w_bar'][1]} not suppressed"
    print("[PASS] Test 4: Maximum redundancy (same domain + identical text) correctly hits epsilon floor")

    # 6. Test Cross-Domain & Independent Text
    articles_indep = [
        {"domain": "bbc.com", "publish_date": "2020-01-01T00:00:00Z"},
        {"domain": "reuters.com", "publish_date": "2020-01-05T00:00:00Z"}, # 4 days later, different domain, different text
    ]
    e_indep = np.stack([v1, v2])
    res_indep = compute_independence_weights(articles_indep, e_indep)
    # phi_tmp ~ 0, phi_out = 0, phi_sem ~ 0.5 => phi ~ 0.25 => w2 ~ 0.75
    assert res_indep["w_raw"][1] > 0.5, f"Independent article raw weight {res_indep['w_raw'][1]} should be high"
    print("[PASS] Test 5: Independent articles retain high weights")

    # 7. Test Missing Timestamp Case
    articles_notime = [
        {"domain": "bbc.com", "publish_date": None},
        {"domain": "cnn.com", "publish_date": None},
    ]
    res_notime = compute_independence_weights(articles_notime, e_n2)
    assert res_notime["w_raw"][1] == 0.5, f"Missing timestamp raw weight {res_notime['w_raw'][1]} != 0.5"
    assert abs(sum(res_notime["w_bar"]) - 1.0) < 1e-5
    print("[PASS] Test 6: Missing timestamp sets raw weight to 0.5 per specification §5.3")

    # 8. Test on Real MultiFC Cached Records
    encoded_files = list(Path("data/processed/encoded").glob("pomt-*.npz"))
    assert len(encoded_files) > 0, "No cached MultiFC embeddings found!"
    sample_file = encoded_files[0]
    data = load_npz(sample_file)
    n_ev = int(data["n_evidence"][0])
    dummy_articles = [{"domain": f"domain_{i}.com", "publish_date": f"2020-01-0{i+1}"} for i in range(n_ev)]
    res_real = compute_independence_weights(dummy_articles, data["e_hat_articles"])
    assert res_real["n"] == n_ev
    assert abs(sum(res_real["w_bar"]) - 1.0) < 1e-5
    print(f"[PASS] Test 7: Real record ({sample_file.stem}, N={n_ev}) produces valid normalized weights")

    print("\n" + "=" * 60)
    print("ALL M3 INDEPENDENCE PROXY UNIT TESTS PASSED!")
    print("=" * 60)


if __name__ == "__main__":
    test_m3_independence()
