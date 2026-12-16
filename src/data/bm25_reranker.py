"""
src/data/bm25_reranker.py

Local BM25 re-ranking of GDELT-returned articles by relevance to the claim.
Applied AFTER text extraction so IDF is computed over the retrieved set.

Spec reference: algorithm_spec.md §3.2 Stage 2
"""
from __future__ import annotations

import re
from typing import Any

from rank_bm25 import BM25Okapi

from src.utils.logging_utils import get_logger

logger = get_logger(__name__)

# BM25 hyperparameters (from spec §11 / default_config.yaml)
K1 = 1.5
B  = 0.75


def _tokenize(text: str) -> list[str]:
    """Lowercase, strip punctuation, split on whitespace."""
    text = re.sub(r"[^a-zA-Z0-9\s]", " ", text.lower())
    return [t for t in text.split() if len(t) > 1]


def rerank_articles(
    claim_text: str,
    articles: list[dict[str, Any]],
    text_key: str = "text",
) -> list[dict[str, Any]]:
    """
    Re-rank articles by BM25 score computed locally over the extracted texts.
    Articles without usable text receive score 0 and sort to the bottom.

    Args:
        claim_text: The claim text used as the BM25 query.
        articles:   List of article dicts; each must have text_key field.
        text_key:   Key in article dict containing the body text.

    Returns:
        Same list sorted by BM25 score descending; score added as 'bm25_score'.
    """
    if not articles:
        return []

    query_tokens = _tokenize(claim_text)
    if not query_tokens:
        logger.warning("BM25: empty query tokens — returning articles unsorted")
        for art in articles:
            art["bm25_score"] = 0.0
        return articles

    # Build corpus from article texts
    corpus_tokens = [_tokenize(art.get(text_key, "")) for art in articles]

    # BM25Okapi accepts k1 and b directly; uses Okapi BM25 formula
    bm25 = BM25Okapi(corpus_tokens, k1=K1, b=B)
    scores = bm25.get_scores(query_tokens)

    for art, score in zip(articles, scores):
        art["bm25_score"] = float(score)

    # Sort descending; stable sort preserves GDELT order for equal scores
    sorted_articles = sorted(articles, key=lambda a: a["bm25_score"], reverse=True)
    logger.debug(
        f"BM25 re-ranked {len(sorted_articles)} articles; "
        f"top score={sorted_articles[0]['bm25_score']:.4f}"
        if sorted_articles else "BM25: no articles to rank"
    )
    return sorted_articles
