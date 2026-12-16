"""
src/models/contradiction.py

Module M4: Contradiction Detection
  1. Extract top-L_nli=3 claim-relevant sentences per article (via SBERT sim to e_hat_claim)
  2. Run frozen NLI model (cross-encoder/nli-deberta-v3-large) on all sentence pairs between articles
  3. Compute pairwise contradiction score k_ij = max_{sigma in S_i, rho in S_j} P(contradiction | sigma, rho)
  4. Construct symmetric contradiction matrix K_sym = (K + K^T) / 2
  5. Compute global contradiction signal kappa_c = (2 / (N*(N-1))) * sum_{i < j} K_sym_{ij}
  6. Apply C-2 boundary condition: kappa_c = 0 when N < 2

Spec reference: research/algorithm_spec.md §6.1–§6.4
"""
from __future__ import annotations

import itertools
import re
from pathlib import Path
from typing import Any

import numpy as np
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification

from src.utils.logging_utils import get_logger
from src.utils.data_io import save_json, load_json, exists

logger = get_logger(__name__)

import os

# Configure PyTorch CPU threads for maximum throughput
if hasattr(os, "cpu_count") and os.cpu_count():
    torch.set_num_threads(os.cpu_count())

CONTRADICTION_DIR = Path("data/processed/contradiction")
NLI_MODEL_NAME    = "cross-encoder/nli-deberta-v3-large"
NLI_SENTENCES     = 3     # L_nli: top sentences to extract per article (Spec §6.2)
NLI_MAX_TOKENS    = 128   # Sentence pairs are short (<100 tokens); 128 gives 16x attention speedup over 512


def _split_sentences(text: str) -> list[str]:
    """Split article text into clean sentences using regex heuristic (robust and fast)."""
    if not text or not text.strip():
        return []
    # Clean text
    cleaned = text.strip().replace("\r\n", " ").replace("\n", " ")
    # Split on sentence boundaries
    raw_sents = re.split(r'(?<=[.!?])\s+', cleaned)
    # Filter short or empty fragments
    sents = [s.strip() for s in raw_sents if len(s.strip()) >= 15]
    if not sents and len(cleaned) >= 10:
        return [cleaned]
    return sents


def _top_sentences_by_sim(
    sentences: list[str],
    e_hat_claim: np.ndarray,
    sbert_model,
    top_k: int = NLI_SENTENCES,
) -> list[str]:
    """
    Select top_k sentences from article with highest cosine similarity
    to the claim embedding e_hat_claim. Returns list of sentence strings.
    """
    if not sentences:
        return []
    if len(sentences) <= top_k:
        return sentences

    # Encode sentences with SBERT
    if hasattr(sbert_model, "encode"):
        sent_embs = sbert_model.encode(sentences, normalize=True)
    elif hasattr(sbert_model, "encode_sentences"):
        sent_embs = sbert_model.encode_sentences(sentences)
    else:
        sent_embs = np.array([sbert_model(s) for s in sentences])

    # Cosine similarities to e_hat_claim (both are L2-normalized)
    sims = np.dot(sent_embs, e_hat_claim)
    top_indices = np.argsort(sims)[::-1][:top_k]
    # Preserve chronological order among top selected sentences
    return [sentences[i] for i in sorted(top_indices)]


class NLIModel:
    """Frozen DeBERTa-v3-large NLI model for contradiction detection."""

    def __init__(self, model_name: str = NLI_MODEL_NAME, device: str | None = None):
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        logger.info(f"Loading NLI model: {model_name} on {self.device} (frozen)")
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForSequenceClassification.from_pretrained(model_name)
        self.model.to(self.device)
        # Freeze 100% of parameters per spec §9.5
        for param in self.model.parameters():
            param.requires_grad = False
        self.model.eval()

        # Map label indices
        id2label = self.model.config.id2label
        self.contra_idx = 0
        self.entail_idx = 1
        self.neutral_idx = 2
        for idx, lbl in id2label.items():
            l_str = str(lbl).lower()
            if "contra" in l_str:
                self.contra_idx = int(idx)
            elif "entail" in l_str:
                self.entail_idx = int(idx)
            elif "neut" in l_str:
                self.neutral_idx = int(idx)
        logger.info(f"NLI label indices: contradiction={self.contra_idx}, entailment={self.entail_idx}, neutral={self.neutral_idx}")

    def predict_3way_probs(self, premise: str, hypothesis: str) -> tuple[float, float, float]:
        """
        Return (P(contradiction), P(entailment), P(neutral)) for a premise-hypothesis pair.
        """
        if not premise.strip() or not hypothesis.strip():
            return 0.0, 0.0, 1.0
        inputs = self.tokenizer(
            premise, hypothesis,
            return_tensors="pt",
            max_length=NLI_MAX_TOKENS,
            truncation=True,
            padding=True,
        ).to(self.device)
        with torch.no_grad():
            logits = self.model(**inputs).logits
        probs = torch.softmax(logits, dim=-1)[0].cpu().numpy()
        return float(probs[self.contra_idx]), float(probs[self.entail_idx]), float(probs[self.neutral_idx])

    def predict_batch_contradiction(
        self, pairs: list[tuple[str, str]], batch_size: int = 128
    ) -> list[float]:
        """Batched inference returning P(contradiction) for a list of (premise, hypothesis) tuples."""
        if not pairs:
            return []
        all_contra = []
        with torch.inference_mode():
            for b_start in range(0, len(pairs), batch_size):
                batch_pairs = pairs[b_start : b_start + batch_size]
                premises = [p[0] for p in batch_pairs]
                hypotheses = [p[1] for p in batch_pairs]
                inputs = self.tokenizer(
                    premises, hypotheses,
                    return_tensors="pt",
                    max_length=NLI_MAX_TOKENS,
                    truncation=True,
                    padding=True,
                ).to(self.device)
                logits = self.model(**inputs).logits
                probs = torch.softmax(logits, dim=-1).cpu().numpy()
                for p in probs:
                    all_contra.append(float(p[self.contra_idx]))
        return all_contra


def compute_contradiction(
    articles: list[dict[str, Any]],
    e_hat_claim: np.ndarray,
    sbert_model,
    nli_model: NLIModel,
    top_k: int = NLI_SENTENCES,
    symmetrization: str = "mean",
    batch_size: int = 32,
) -> dict[str, Any]:
    """
    Compute full N x N pairwise contradiction matrix K and global kappa_c.

    Spec:
      - k_ij = max_{sigma in S_i, rho in S_j} P(contradiction | sigma, rho)
      - K_sym = (K + K^T) / 2
      - kappa_c = (2 / (N*(N-1))) * sum_{i < j} K_sym_{ij}
      - Boundary: kappa_c = 0 when N < 2 (C-2)
    """
    n = len(articles)

    if n < 2:
        return {
            "K_matrix": [[0.0] * n for _ in range(n)] if n else [],
            "K_sym":    [[0.0] * n for _ in range(n)] if n else [],
            "kappa_c":  0.0,
            "n":        n,
        }

    # Step 1: Extract top-k claim-relevant sentences per article
    all_sentences: list[list[str]] = []
    for art in articles:
        text = art.get("text", "")
        sents = _split_sentences(text)
        if sents:
            selected = _top_sentences_by_sim(sents, e_hat_claim, sbert_model, top_k)
        else:
            selected = []
        all_sentences.append(selected)

    # Step 2: Prepare all ordered pair sentence combinations
    # We collect all needed (premise, hypothesis) pairs to batch evaluate
    pair_meta = []  # List of ((i, j), (idx_sigma, idx_rho), (sigma, rho))
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            s_i = all_sentences[i]
            s_j = all_sentences[j]
            if not s_i or not s_j:
                continue
            for sigma in s_i:
                for rho in s_j:
                    pair_meta.append(((i, j), (sigma, rho)))

    # Step 3: Run batched NLI inference
    all_pairs_text = [pm[1] for pm in pair_meta]
    contra_probs = nli_model.predict_batch_contradiction(all_pairs_text, batch_size=batch_size)

    # Step 4: Aggregate maximum contradiction per article pair
    K = np.zeros((n, n), dtype=np.float32)
    for pm, p_val in zip(pair_meta, contra_probs):
        (i, j) = pm[0]
        if p_val > K[i, j]:
            K[i, j] = p_val

    # Step 5: Symmetrize
    if symmetrization == "mean":
        K_sym = (K + K.T) / 2.0
    elif symmetrization == "max":
        K_sym = np.maximum(K, K.T)
    else:
        raise ValueError(f"Unknown symmetrization mode: {symmetrization}")

    # Step 6: Global contradiction score kappa_c
    upper_vals = [K_sym[i, j] for i in range(n) for j in range(i + 1, n)]
    kappa_c = float(np.mean(upper_vals)) if upper_vals else 0.0

    return {
        "K_matrix": K.tolist(),
        "K_sym":    K_sym.tolist(),
        "kappa_c":  round(kappa_c, 6),
        "n":        n,
    }


def run_contradiction_for_claim(
    claim_id: str,
    articles: list[dict[str, Any]],
    e_hat_claim: np.ndarray,
    sbert_model,
    nli_model: NLIModel,
    top_k: int = NLI_SENTENCES,
    symmetrization: str = "mean",
    batch_size: int = 32,
    save_dir: Path = CONTRADICTION_DIR,
    skip_if_exists: bool = True,
) -> dict[str, Any]:
    """Compute and cache contradiction matrix and score for a single claim."""
    save_dir.mkdir(parents=True, exist_ok=True)
    out_path = save_dir / f"{claim_id}_contradiction.json"

    if skip_if_exists and exists(out_path):
        return load_json(out_path)

    result = compute_contradiction(
        articles=articles,
        e_hat_claim=e_hat_claim,
        sbert_model=sbert_model,
        nli_model=nli_model,
        top_k=top_k,
        symmetrization=symmetrization,
        batch_size=batch_size,
    )
    result["claim_id"] = claim_id
    result["symmetrization"] = symmetrization
    save_json(result, out_path)
    return result
