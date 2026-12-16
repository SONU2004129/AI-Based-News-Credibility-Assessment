"""Unit tests for M3, M5, and evaluation metrics."""
import sys
sys.path.insert(0, '.')
import numpy as np

# ── Test M3 independence proxy ──────────────────────────────────────────
from src.models.independence_proxy import compute_independence_weights

articles = [
    {'seendate_iso': '2018-01-01T08:00:00+00:00', 'domain': 'nytimes.com'},
    {'seendate_iso': '2018-01-01T08:30:00+00:00', 'domain': 'bbc.com'},
    {'seendate_iso': '2018-01-01T08:35:00+00:00', 'domain': 'bbc.com'},
]
rng = np.random.default_rng(42)
e = rng.standard_normal((3, 768)).astype(np.float32)
e /= np.linalg.norm(e, axis=1, keepdims=True)
# Make articles 1 and 2 semantically similar
e[2] = e[1] + rng.standard_normal(768).astype(np.float32) * 0.01
e[2] /= np.linalg.norm(e[2])

result = compute_independence_weights(articles, e)
w_bar = result['w_bar']
print(f"w_raw = {[round(w,4) for w in result['w_raw']]}")
print(f"w_bar = {[round(w,4) for w in w_bar]}")
assert abs(sum(w_bar) - 1.0) < 1e-5, 'w_bar must sum to 1'
assert all(w >= 0 for w in w_bar), 'all w_bar must be non-negative'
# Article 2 (bbc, close time to art 1 also bbc) should have lowest weight
assert w_bar[2] <= w_bar[0], 'Article 3 should have lower weight than article 1'
print("M3 independence proxy: PASS")

# N=1 edge case
result1 = compute_independence_weights(
    [{'seendate_iso': None, 'domain': 'x.com'}],
    e[:1]
)
assert len(result1['w_bar']) == 1
assert abs(result1['w_bar'][0] - 1.0) < 1e-5
print("M3 N=1 edge case: PASS")

# ── Test M5 aggregator ──────────────────────────────────────────────────
from src.models.aggregator import assemble_z_vector

h_claim    = rng.standard_normal(768).astype(np.float32)
h_articles = rng.standard_normal((3, 768)).astype(np.float32)
w_bar_arr  = np.array(w_bar, dtype=np.float32)

for ablation in ('A1','A2','A3','A4','A4b','A5'):
    out = assemble_z_vector(h_claim, h_articles, w_bar_arr, kappa_c=0.3, ablation=ablation)
    z = out['z']
    assert z.shape == (1539,), f"z.shape={z.shape} for {ablation}"
    assert np.isfinite(z).all(), f"NaN/Inf in z for {ablation}"
    a_tilde = out['a_tilde']
    assert abs(a_tilde.sum() - 1.0) < 1e-5, f"a_tilde sum={a_tilde.sum()} for {ablation}"
print("M5 aggregator (A1-A5): PASS")

out_a0 = assemble_z_vector(h_claim, h_articles, w_bar_arr, kappa_c=0.0, ablation='A0')
assert out_a0['z'].shape == (768,), f"A0 z.shape should be 768, got {out_a0['z'].shape}"
print("M5 aggregator (A0): PASS")

# Kappa_c = 0 for ablations that don't use it (A1, A2, A4)
out_a2 = assemble_z_vector(h_claim, h_articles, w_bar_arr, kappa_c=0.5, ablation='A2')
# For A2, kappa_feat in z should be 0.0 (not 0.5)
assert out_a2['z'][768*2] == 0.0, f"A2 should have kappa=0 in z, got {out_a2['z'][768*2]}"
print("M5 aggregator (A2 kappa_c=0 in z): PASS")

# ── Test population std for N=1 ─────────────────────────────────────────
out_n1 = assemble_z_vector(
    h_claim, h_articles[:1], w_bar_arr[:1], kappa_c=0.0, ablation='A4'
)
assert out_n1['std_attn'] == 0.0, "Population std of single element should be 0"
print("M5 population std N=1: PASS")

# ── Test ECE and Brier ──────────────────────────────────────────────────
from src.evaluation.metrics import compute_ece, compute_brier, compute_all_metrics

y_true = np.array([1,1,0,0,1,0,1,0,1,1], dtype=float)
y_prob = np.array([0.9,0.8,0.2,0.1,0.7,0.3,0.6,0.4,0.85,0.75])
ece = compute_ece(y_true, y_prob)
brier = compute_brier(y_true, y_prob)
assert 0 <= ece <= 1, f"ECE={ece}"
assert 0 <= brier <= 1, f"Brier={brier}"
print(f"ECE={ece:.4f}, Brier={brier:.4f}: PASS")

metrics = compute_all_metrics(y_true, y_prob, y_prob)
assert 'macro_f1' in metrics
assert 'ece_cal' in metrics
print("compute_all_metrics: PASS")

# ── Test temperature scaling ────────────────────────────────────────────
from src.training.temperature_scaling import fit_temperature, apply_temperature
# Use logits with moderate values and non-trivially-separable labels
logits = np.array([-0.3, -0.2, 0.1, 0.2, 0.4, -0.1, 0.3, -0.4, 0.5, 0.0])
labels = np.array([0, 1, 0, 1, 1, 0, 1, 0, 1, 0], dtype=float)
T = fit_temperature(logits, labels)
assert T > 0, f"T must be positive, got {T}"
y_cal = apply_temperature(logits, T)
assert y_cal.shape == logits.shape, f"Shape mismatch"
# sigmoid of finite logit / positive T is always in (0,1)
assert all(0.0 < p < 1.0 for p in y_cal), f"Probs outside (0,1): {y_cal}"
print(f"Temperature scaling T={T:.4f}: PASS")



# ── Test McNemar ────────────────────────────────────────────────────────
from src.evaluation.statistical_tests import mcnemar_test
y_t  = np.array([1,1,1,0,0,0,1,0,1,0])
ya   = np.array([1,1,0,0,0,0,1,0,1,0])  # 1 error
yb   = np.array([1,0,1,0,0,1,1,0,0,1])  # 3 errors
mc = mcnemar_test(y_t, ya, yb)
assert 'p_value' in mc
assert 0 <= mc['p_value'] <= 1
print(f"McNemar test p={mc['p_value']:.4f}, type={mc['test_type']}: PASS")

print()
print("=" * 50)
print("ALL UNIT TESTS PASSED")
