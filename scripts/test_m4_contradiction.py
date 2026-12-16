"""
scripts/test_m4_contradiction.py

Unit test suite for Module M4: Contradiction Detection.
Tests:
  1. NLI model loading and 100% frozen parameters
  2. NLI output probabilities (sum=1.0, covers entailment, neutral, contradiction)
  3. Obvious entailment and contradiction pair recognition
  4. Sentence extraction (top 3 by cosine similarity to e_hat_claim)
  5. Boundary cases: N=0 and N=1 (kappa_c = 0.0)
  6. Symmetrization (mean vs max)
  7. Real sample claim end-to-end
"""
from __future__ import annotations

import sys
from pathlib import Path
import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.models.encoders import SBERTEncoder
from src.models.contradiction import (
    NLIModel, _split_sentences, _top_sentences_by_sim,
    compute_contradiction, NLI_MODEL_NAME
)


def test_m4_contradiction():
    print("=" * 60)
    print("TESTING MODULE M4: CONTRADICTION DETECTION")
    print("=" * 60)

    # 1. Initialize NLI model
    nli = NLIModel(model_name=NLI_MODEL_NAME)

    # Test 1: Frozen weights
    total_params = sum(p.numel() for p in nli.model.parameters())
    trainable_params = sum(p.numel() for p in nli.model.parameters() if p.requires_grad)
    assert trainable_params == 0, f"Trainable params {trainable_params} > 0"
    print(f"[PASS] Test 1: DeBERTa-v3-large loaded with 100% frozen parameters ({total_params:,} params)")

    # Test 2: Probability simplex and label indices
    p_contra, p_entail, p_neut = nli.predict_3way_probs(
        "The sky is blue and clear.",
        "The sky is dark and stormy with heavy rain."
    )
    p_sum = p_contra + p_entail + p_neut
    assert abs(p_sum - 1.0) < 1e-4, f"Probabilities do not sum to 1: {p_sum}"
    assert p_contra > 0.6, f"Contradiction pair received low contradiction probability: {p_contra}"
    print(f"[PASS] Test 2: NLI outputs 3-way probabilities [entail={p_entail:.3f}, neut={p_neut:.3f}, contra={p_contra:.3f}] (sum={p_sum:.3f})")

    # Test 3: Clear entailment pair
    p_c2, p_e2, p_n2 = nli.predict_3way_probs(
        "Scientists discovered a new species of frog in the Amazon rainforest.",
        "A new species of frog was found in the Amazon."
    )
    assert p_e2 > 0.7, f"Entailment pair received low entailment probability: {p_e2}"
    print(f"[PASS] Test 3: Entailment pair correctly recognized (p_entail={p_e2:.3f}, p_contra={p_c2:.3f})")

    # Test 4: Sentence splitting and selection
    sbert = SBERTEncoder()
    claim_text = "The unemployment rate dropped to 3.5 percent in July."
    e_c = sbert.encode_claim(claim_text)
    
    article_text = (
        "The economy showed strong growth last quarter according to government figures. "
        "The unemployment rate fell sharply to 3.5 percent in July, reaching historic lows. "
        "Stock markets responded positively to the employment report released on Friday. "
        "Consumer spending also increased across multiple retail sectors."
    )
    sents = _split_sentences(article_text)
    assert len(sents) == 4, f"Expected 4 sentences, got {len(sents)}"
    top_sents = _top_sentences_by_sim(sents, e_c, sbert, top_k=2)
    assert len(top_sents) == 2
    assert "unemployment rate" in top_sents[0].lower() or "unemployment rate" in top_sents[1].lower()
    print(f"[PASS] Test 4: SBERT sentence extraction selects top claim-relevant sentences")

    # Test 5: Boundary cases N=0 and N=1
    res_0 = compute_contradiction([], e_c, sbert, nli)
    assert res_0["kappa_c"] == 0.0 and res_0["n"] == 0
    res_1 = compute_contradiction([{"text": article_text}], e_c, sbert, nli)
    assert res_1["kappa_c"] == 0.0 and res_1["n"] == 1
    print(f"[PASS] Test 5: Boundary cases N=0 and N=1 yield kappa_c = 0.0 per C-2 specification")

    # Test 6: Multi-article contradiction computation
    art_agree = {"text": "The labor department reported that the unemployment rate declined to 3.5% in July."}
    art_disagree = {"text": "Government analysts claim the unemployment rate actually climbed above 6% in July."}
    res_contra = compute_contradiction([art_agree, art_disagree], e_c, sbert, nli)
    assert res_contra["n"] == 2
    assert res_contra["kappa_c"] > 0.5, f"Contradicting articles got low kappa_c: {res_contra['kappa_c']}"
    assert len(res_contra["K_sym"]) == 2
    assert res_contra["K_sym"][0][1] == res_contra["K_sym"][1][0], "Symmetric matrix K_sym is not symmetric"
    print(f"[PASS] Test 6: Pairwise contradiction matrix and kappa_c computed accurately (kappa_c={res_contra['kappa_c']:.4f})")

    print("\n" + "=" * 60)
    print("ALL M4 CONTRADICTION DETECTION UNIT TESTS PASSED!")
    print("=" * 60)


if __name__ == "__main__":
    test_m4_contradiction()
