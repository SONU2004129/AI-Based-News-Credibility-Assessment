"""
scripts/demo_single_claim.py

Live Single-Claim Inference Demonstration Wrapper for NTCC Project:
“AI-Based News Credibility Assessment: A Multi-Source Evidence Fusion Framework
 with Source Independence Modeling and Contradiction Detection”

Runs the end-to-end M2 -> M3 -> M4 -> M5 -> M6 inference pipeline on any unseen
claim and set of evidence articles using the frozen model checkpoints (A5)
and fitted temperature calibration scalar (T = 0.5589).

Usage:
  python scripts/demo_single_claim.py
  python scripts/demo_single_claim.py --claim "Custom claim text" --articles sample.json
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any

# Ensure project root is in path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import numpy as np
import torch

from src.models.encoders import SBERTEncoder, RoBERTaEncoder
from src.models.independence_proxy import compute_independence_weights
from src.models.contradiction import NLIModel, compute_contradiction
from src.models.aggregator import assemble_z_vector
from src.models.credibility_head import CredibilityMLP, compute_uncertainty
from src.training.temperature_scaling import apply_temperature


# Default Sample Event: Nepal Flood Reporting Case Study
DEFAULT_CLAIM = "Floods and landslides triggered by heavy monsoon rains destroyed houses and displaced hundreds of families in Nepal."

DEFAULT_ARTICLES = [
    {
        "title": "Severe flooding and landslides hit central Nepal after relentless monsoon rains",
        "domain": "kathmandupost.com",
        "seendate_iso": "2026-08-15T06:00:00+00:00",
        "text": (
            "Incessant monsoon rains over the past 48 hours have triggered massive flash floods and landslides "
            "across multiple districts in central and eastern Nepal. Local disaster management officials reported "
            "that over eighty residential houses have been completely submerged or washed away, forcing hundreds of "
            "villagers to seek shelter in community schools and temporary relief tents. Rescue operations by the "
            "Nepal Army and Armed Police Force are currently underway."
        ),
    },
    {
        "title": "Nepal monsoon disaster: Over 80 homes destroyed as rivers overflow",
        "domain": "reuters.com",
        "seendate_iso": "2026-08-15T07:30:00+00:00",
        "text": (
            "Monsoon flash floods and landslides in Nepal have destroyed dozens of homes and displaced hundreds of "
            "people across central districts, government authorities said on Friday. Emergency response teams have "
            "been deployed to provide food rations, clean drinking water, and temporary shelter to displaced families."
        ),
    },
    {
        "title": "Heavy rains trigger landslides across Nepal, destroying dozens of homes",
        "domain": "bbc.com",
        "seendate_iso": "2026-08-15T08:15:00+00:00",
        "text": (
            "Heavy monsoon rainfall has caused severe flooding and landslides in Nepal, destroying houses and cutting "
            "off road connectivity in hilly districts. Hundreds of residents have been relocated to safer ground "
            "as rivers continue to flow above the danger mark."
        ),
    },
    {
        "title": "Flooding updates: Central Nepal districts face severe infrastructure damage",
        "domain": "nepalnews.com",
        "seendate_iso": "2026-08-15T09:00:00+00:00",
        "text": (
            "Disaster management personnel in Nepal confirmed that heavy monsoon rains have caused rivers to breach "
            "their embankments, flooding residential neighborhoods and damaging roads and power lines. Local "
            "authorities are coordinating emergency relief distribution for affected communities."
        ),
    },
]


def load_model_and_temperature(device: str = "cpu") -> tuple[CredibilityMLP, float]:
    """Load pre-trained A5 checkpoint and temperature scaling constant."""
    checkpoint_path = PROJECT_ROOT / "experiments" / "results" / "A5" / "model_checkpoint.pt"
    temp_path = PROJECT_ROOT / "experiments" / "results" / "A5" / "temperature.json"

    if not checkpoint_path.exists():
        raise FileNotFoundError(f"Checkpoint not found at {checkpoint_path}")
    if not temp_path.exists():
        raise FileNotFoundError(f"Temperature JSON not found at {temp_path}")

    # Load Credibility Head MLP (1539 -> 256 -> 1)
    mlp_model = CredibilityMLP(input_dim=1539, hidden_dim=256)
    checkpoint = torch.load(checkpoint_path, map_location=device)
    if isinstance(checkpoint, dict) and "state_dict" in checkpoint:
        mlp_model.load_state_dict(checkpoint["state_dict"])
    else:
        mlp_model.load_state_dict(checkpoint)
    mlp_model.to(device)
    mlp_model.eval()

    # Load fitted temperature scalar
    with open(temp_path, "r") as f:
        temp_data = json.load(f)
    temperature_t = float(temp_data.get("temperature_T", 0.5589))

    return mlp_model, temperature_t


def run_pipeline(
    claim_text: str,
    articles: list[dict[str, Any]],
    device: str = "cpu",
) -> dict[str, Any]:
    """
    Execute full M2 -> M3 -> M4 -> M5 -> M6 inference for one claim and N articles.
    """
    n_articles = len(articles)
    if n_articles == 0:
        raise ValueError("At least 1 evidence article is required for multi-source credibility scoring.")

    print("=" * 80)
    print("NTCC RESEARCH PIPELINE — LIVE SINGLE-CLAIM INFERENCE DEMONSTRATION")
    print("=" * 80)
    print(f"Target Claim: {claim_text}")
    print(f"Evidence Set: {n_articles} articles | Inference Device: {device.upper()}")
    print("-" * 80)

    # -------------------------------------------------------------------------
    # STEP 1: MODULE M2 — FROZEN TRANSFORMER ENCODINGS
    # -------------------------------------------------------------------------
    print("\n[Module M2] Extracting frozen contextual & semantic representations...")
    sbert_encoder = SBERTEncoder(device=device)
    roberta_encoder = RoBERTaEncoder(device=device)

    # SBERT dense sentence embeddings (L2-normalized in R^768)
    e_hat_claim = sbert_encoder.encode_claim(claim_text)
    e_hat_articles = sbert_encoder.encode_articles(articles)

    # RoBERTa contextual CLS embeddings (in R^768)
    h_claim = roberta_encoder.encode_claim_only(claim_text)
    h_articles = roberta_encoder.encode_claim_article_pairs(claim_text, articles)
    print(f"  [OK] Claim SBERT embedding: shape {e_hat_claim.shape}, L2-norm = {np.linalg.norm(e_hat_claim):.4f}")
    print(f"  [OK] Article SBERT embeddings: shape {e_hat_articles.shape}")
    print(f"  [OK] Claim RoBERTa CLS representation: shape {h_claim.shape}")
    print(f"  [OK] Claim-Evidence RoBERTa CLS representations: shape {h_articles.shape}")

    # -------------------------------------------------------------------------
    # STEP 2: MODULE M3 — SOURCE INDEPENDENCE & REDUNDANCY MODELING
    # -------------------------------------------------------------------------
    print("\n[Module M3] Computing pairwise source independence proxy & weights...")
    indep_res = compute_independence_weights(articles, e_hat_articles)
    w_raw = indep_res["w_raw"]
    w_bar = indep_res["w_bar"]
    phi_matrix = indep_res["phi_matrix"]

    print("  Per-Article Independence Weights:")
    for idx, art in enumerate(articles):
        domain = art.get("domain", "unknown")
        ts = art.get("seendate_iso", "no timestamp")
        print(f"    * Doc {idx+1} [{domain:18s} | {ts[:19]}]: Raw w={w_raw[idx]:.4f} -> Normalized w_bar={w_bar[idx]:.4f}")

    # -------------------------------------------------------------------------
    # STEP 3: MODULE M4 — CROSS-ENCODER NLI CONTRADICTION DETECTION
    # -------------------------------------------------------------------------
    print("\n[Module M4] Evaluating cross-document contradiction via DeBERTa-v3 NLI...")
    nli_model = NLIModel(device=device)
    contra_res = compute_contradiction(
        articles=articles,
        e_hat_claim=e_hat_claim,
        sbert_model=sbert_encoder,
        nli_model=nli_model,
        top_k=3,
        batch_size=32,
    )
    kappa_c = float(contra_res["kappa_c"])
    print(f"  [OK] Global Contradiction Index (kappa_c): {kappa_c:.4f} (range: [0, 1])")

    # -------------------------------------------------------------------------
    # STEP 4: MODULE M5 — INDEPENDENCE-MODULATED EVIDENCE AGGREGATION
    # -------------------------------------------------------------------------
    print("\n[Module M5] Assembling 1539-dimensional multi-source feature vector...")
    agg_res = assemble_z_vector(
        h_claim=h_claim,
        h_articles=h_articles,
        w_bar=np.array(w_bar, dtype=np.float32),
        kappa_c=kappa_c,
        ablation="A5",
    )
    z_vector = agg_res["z"]
    a_tilde = agg_res["a_tilde"]
    print(f"  [OK] Feature vector z shape: {z_vector.shape} (768 + 768 + 1 + 1 + 1 = 1539)")
    print(f"  [OK] Modulated attention weights (a_tilde): {[round(float(a), 4) for a in a_tilde]}")

    # -------------------------------------------------------------------------
    # STEP 5: MODULE M6 — CREDIBILITY SCORING & TEMPERATURE CALIBRATION
    # -------------------------------------------------------------------------
    print("\n[Module M6] Scoring via pre-trained MLP head & post-hoc calibration...")
    mlp_model, temp_t = load_model_and_temperature(device=device)

    z_tensor = torch.from_numpy(z_vector).unsqueeze(0).to(device)
    with torch.no_grad():
        raw_logit = mlp_model.predict_logit(z_tensor).cpu().numpy()
        raw_prob = float(torch.sigmoid(torch.tensor(raw_logit[0])).item())

        # Apply temperature scaling
        cal_prob = float(apply_temperature(raw_logit, temp_t)[0])

    # Composite Uncertainty
    uncertainty = compute_uncertainty(y_hat=cal_prob, kappa_c=kappa_c)

    # -------------------------------------------------------------------------
    # FINAL SUMMARY REPORT
    # -------------------------------------------------------------------------
    print("\n" + "=" * 80)
    print("FINAL CREDIBILITY ASSESSMENT SUMMARY")
    print("=" * 80)
    print(f"Input Claim               : {claim_text}")
    print(f"Evidence Volume           : {n_articles} articles across {len(set(a.get('domain','') for a in articles))} distinct domains")
    print(f"Raw Veracity Probability  : {raw_prob * 100:.2f}%")
    print(f"Calibrated Credibility    : {cal_prob * 100:.2f}% (Temperature T = {temp_t:.4f})")
    print(f"Contradiction Score       : {kappa_c:.4f} ({'Low conflict' if kappa_c < 0.2 else 'High dispute'})")
    print(f"Composite Uncertainty     : {uncertainty * 100:.2f}%")

    # Qualitative verdict
    if cal_prob >= 0.75 and uncertainty < 0.35:
        verdict = "HIGHLY CREDIBLE (Strong independent corroboration & low contradiction)"
    elif cal_prob >= 0.55:
        verdict = "LIKELY CREDIBLE (Supported by available evidence)"
    elif cal_prob <= 0.25 and uncertainty < 0.35:
        verdict = "HIGHLY UNCREDIBLE (Refuted or unsubstantiated)"
    elif cal_prob <= 0.45:
        verdict = "LIKELY UNCREDIBLE / DISPUTED"
    else:
        verdict = "UNCERTAIN / AMBIGUOUS EVIDENCE"

    print(f"Veracity Assessment       : {verdict}")
    print("=" * 80)

    return {
        "claim": claim_text,
        "n_articles": n_articles,
        "raw_prob": raw_prob,
        "cal_prob": cal_prob,
        "temperature": temp_t,
        "kappa_c": kappa_c,
        "uncertainty": uncertainty,
        "verdict": verdict,
        "w_raw": [float(w) for w in w_raw],
        "w_bar": [float(w) for w in w_bar],
        "a_tilde": [float(a) for a in a_tilde],
    }


def main():
    parser = argparse.ArgumentParser(description="Live Single-Claim Inference for NTCC Credibility Assessment")
    parser.add_argument("--claim", type=str, default=DEFAULT_CLAIM, help="Claim statement text")
    parser.add_argument("--articles", type=str, default=None, help="Path to JSON file containing list of articles")
    parser.add_argument("--device", type=str, default=None, help="Device: cuda or cpu")

    args = parser.parse_args()

    # Determine device
    device = args.device or ("cuda" if torch.cuda.is_available() else "cpu")

    # Load articles
    if args.articles:
        art_path = Path(args.articles)
        if not art_path.exists():
            print(f"Error: Articles file {art_path} not found.")
            sys.exit(1)
        with open(art_path, "r", encoding="utf-8") as f:
            articles = json.load(f)
    else:
        articles = DEFAULT_ARTICLES

    run_pipeline(claim_text=args.claim, articles=articles, device=device)


if __name__ == "__main__":
    main()
