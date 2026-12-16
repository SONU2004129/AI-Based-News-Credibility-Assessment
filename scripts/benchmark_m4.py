"""scripts/benchmark_m4.py"""
import time, os, sys
from pathlib import Path
import torch

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.models.encoders import SBERTEncoder
from src.models.contradiction import NLIModel, compute_contradiction
from src.data.multifc_loader import load_multifc_split
from src.utils.data_io import load_npz

torch.set_num_threads(os.cpu_count() or 8)
print("Using CPU threads:", torch.get_num_threads())

sbert = SBERTEncoder()
nli = NLIModel()

claims = load_multifc_split("dev", portal="pomt", filter_ambiguous=True)[:5]
t_start = time.time()
for c in claims:
    t0 = time.time()
    cid = c["claim_id"]
    enc = load_npz(f"data/processed/encoded/{cid}.npz")
    res = compute_contradiction(c["articles"], enc["e_hat_claim"], sbert, nli, top_k=3, batch_size=128)
    dt = time.time() - t0
    print(f"{cid}: kappa={res['kappa_c']:.4f}, N={res['n']}, time={dt:.2f}s")

print(f"Average time per claim: {(time.time()-t_start)/len(claims):.2f}s")
