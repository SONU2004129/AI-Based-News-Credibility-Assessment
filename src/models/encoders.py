"""
src/models/encoders.py

Module M2: Text & Evidence Encoding
  - SBERT (all-mpnet-base-v2, frozen): L2-normalized sentence embeddings e_c in R^768, e_i in R^768
  - RoBERTa-base (frozen per C-4 policy): Contextual CLS embeddings h_c in R^768, h_i in R^768

Spec reference: research/algorithm_spec.md §4.1, §4.2, §9.5
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import numpy as np
import torch
from sentence_transformers import SentenceTransformer
from transformers import AutoTokenizer, AutoModel

from src.utils.logging_utils import get_logger
from src.utils.data_io import save_npz, load_npz, exists

logger = get_logger(__name__)

SBERT_MODEL_NAME   = "all-mpnet-base-v2"
ROBERTA_MODEL_NAME = "roberta-base"
MAX_ROBERTA_TOKENS = 512
MAX_CLAIM_TOKENS   = 128
MAX_ARTICLE_TOKENS = 380

ENCODED_DIR = Path("data/processed/encoded")


class SBERTEncoder:
    """Frozen SBERT encoder (all-mpnet-base-v2) for independence proxy and contradiction module."""

    def __init__(self, model_name: str = SBERT_MODEL_NAME, device: str | None = None):
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        logger.info(f"Loading SBERT model: {model_name} on {self.device} (frozen)")
        self.model = SentenceTransformer(model_name, device=self.device)
        # Explicitly freeze all parameters
        for param in self.model.parameters():
            param.requires_grad = False
        self.model.eval()

    def encode(self, texts: list[str], normalize: bool = True, batch_size: int = 64) -> np.ndarray:
        """Encode list of texts. Returns (len(texts), 768) float32 array, L2-normalized."""
        if not texts:
            return np.zeros((0, 768), dtype=np.float32)
        with torch.no_grad():
            embeddings = self.model.encode(
                texts,
                batch_size=batch_size,
                normalize_embeddings=normalize,
                show_progress_bar=False,
                convert_to_numpy=True,
            )
        return embeddings.astype(np.float32)

    def encode_articles(self, articles: list[dict], batch_size: int = 64) -> np.ndarray:
        """Encode evidence articles texts. Returns (N, 768)."""
        texts = [art.get("text", "").strip() or art.get("title", "").strip() for art in articles]
        return self.encode(texts, normalize=True, batch_size=batch_size)

    def encode_claim(self, claim_text: str) -> np.ndarray:
        """Encode claim text alone. Returns (768,) L2-normalized."""
        return self.encode([claim_text], normalize=True)[0]


class RoBERTaEncoder:
    """Frozen RoBERTa-base encoder for contextual CLS representations.
    Encoder is frozen for ALL ablations per C-4 policy (algorithm_spec.md §9.5).
    """

    def __init__(self, model_name: str = ROBERTA_MODEL_NAME, device: str | None = None):
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        logger.info(f"Loading RoBERTa model: {model_name} on {self.device} (frozen)")
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModel.from_pretrained(model_name).to(self.device)
        # Explicitly freeze ALL parameters (C-4 policy)
        for param in self.model.parameters():
            param.requires_grad = False
        self.model.eval()

    def encode_claim_only(self, claim_text: str) -> np.ndarray:
        """Encode claim text alone. Returns [CLS] embedding (768,)."""
        inputs = self.tokenizer(
            claim_text,
            return_tensors="pt",
            max_length=MAX_CLAIM_TOKENS,
            truncation=True,
            padding=False,
        ).to(self.device)
        with torch.no_grad():
            outputs = self.model(**inputs)
        return outputs.last_hidden_state[0, 0, :].cpu().numpy().astype(np.float32)

    def encode_pairs_batched(
        self,
        claim_text: str,
        article_texts: list[str],
        batch_size: int = 32,
    ) -> np.ndarray:
        """
        Encode list of (claim, article) pairs in batches.
        Returns (N, 768) float32 array of [CLS] tokens.
        """
        if not article_texts:
            return np.zeros((0, 768), dtype=np.float32)

        cls_list = []
        for i in range(0, len(article_texts), batch_size):
            batch_art = article_texts[i : i + batch_size]
            pairs = [(claim_text, art) for art in batch_art]

            encoded = self.tokenizer(
                pairs,
                padding=True,
                truncation=True,
                max_length=MAX_ROBERTA_TOKENS,
                return_tensors="pt",
            ).to(self.device)

            with torch.no_grad():
                outputs = self.model(**encoded)
                # Extract [CLS] token (index 0) for each sequence in batch
                cls_vecs = outputs.last_hidden_state[:, 0, :].cpu().numpy().astype(np.float32)
                cls_list.append(cls_vecs)

        return np.vstack(cls_list)

    def encode_claim_article_pairs(
        self,
        claim_text: str,
        articles: list[dict],
        batch_size: int = 32,
    ) -> np.ndarray:
        """Encode all evidence items for a claim paired with the claim."""
        texts = [art.get("text", "").strip() or art.get("title", "").strip() for art in articles]
        return self.encode_pairs_batched(claim_text, texts, batch_size=batch_size)


def encode_single_claim(
    claim_record: dict[str, Any],
    sbert_encoder: SBERTEncoder,
    roberta_encoder: RoBERTaEncoder,
    save_dir: Path = ENCODED_DIR,
    skip_if_exists: bool = True,
) -> dict[str, Any]:
    """
    Compute and cache M2 encodings for a single claim record.

    Cached file: <save_dir>/<claim_id>.npz
    Contents:
      - e_hat_claim: (768,) L2-normalized float32 SBERT embedding
      - e_hat_articles: (N, 768) L2-normalized float32 SBERT embeddings
      - h_claim: (768,) float32 RoBERTa CLS embedding
      - h_articles: (N, 768) float32 RoBERTa CLS embeddings
      - claim_id: str
      - n_evidence: int
      - label: int (-1 if None)
    """
    save_dir.mkdir(parents=True, exist_ok=True)
    cid = claim_record["claim_id"]
    out_path = save_dir / f"{cid}.npz"

    if skip_if_exists and exists(out_path):
        data = load_npz(out_path)
        return data

    claim_text = claim_record["claim_text"]
    articles = claim_record.get("articles", [])
    n_ev = len(articles)
    label_val = claim_record.get("label")
    label_int = label_val if label_val is not None else -1

    # 1. SBERT Encodings
    e_claim = sbert_encoder.encode_claim(claim_text)
    e_articles = sbert_encoder.encode_articles(articles) if n_ev > 0 else np.zeros((0, 768), dtype=np.float32)

    # 2. RoBERTa Encodings
    h_claim = roberta_encoder.encode_claim_only(claim_text)
    h_articles = roberta_encoder.encode_claim_article_pairs(claim_text, articles) if n_ev > 0 else np.zeros((0, 768), dtype=np.float32)

    data_to_save = {
        "e_hat_claim":    e_claim,
        "e_hat_articles": e_articles,
        "h_claim":        h_claim,
        "h_articles":     h_articles,
        "claim_id":       np.array([cid]),
        "n_evidence":     np.array([n_ev]),
        "label":          np.array([label_int]),
    }

    save_npz(out_path, **data_to_save)
    return data_to_save
