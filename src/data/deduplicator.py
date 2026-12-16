"""
src/data/deduplicator.py

Remove near-identical articles using character-level Jaccard similarity
on character 5-gram shingles.

Spec reference: algorithm_spec.md §3.2 Stage 5
  Jaccard(a_i, a_j) = |shingles(a_i) ∩ shingles(a_j)| / |shingles(a_i) ∪ shingles(a_j)|
  Remove a_j if Jaccard > θ_dedup = 0.9
"""
from __future__ import annotations

from typing import Any

from src.utils.logging_utils import get_logger

logger = get_logger(__name__)

SHINGLE_SIZE   = 5     # character n-gram size
DEDUP_THRESHOLD = 0.9  # θ_dedup


def _shingles(text: str, n: int = SHINGLE_SIZE) -> set[str]:
    """Return the set of character n-grams of text."""
    text = " ".join(text.lower().split())   # normalize whitespace
    if len(text) < n:
        return {text}
    return {text[i:i+n] for i in range(len(text) - n + 1)}


def jaccard(text_a: str, text_b: str, n: int = SHINGLE_SIZE) -> float:
    """Compute character-level Jaccard similarity between two texts."""
    a = _shingles(text_a, n)
    b = _shingles(text_b, n)
    if not a and not b:
        return 1.0
    intersection = len(a & b)
    union = len(a | b)
    return intersection / union if union > 0 else 0.0


def deduplicate(
    articles: list[dict[str, Any]],
    text_key: str = "text",
    threshold: float = DEDUP_THRESHOLD,
    shingle_n: int = SHINGLE_SIZE,
) -> list[dict[str, Any]]:
    """
    Remove near-duplicate articles using character-level Jaccard.

    Iterates in BM25 score order (highest first); keeps the first article
    and removes any later article with Jaccard > threshold against any
    already-kept article.

    Args:
        articles:  List of article dicts, assumed sorted by BM25 score descending.
        text_key:  Key containing article body text.
        threshold: Jaccard threshold above which a_j is considered a duplicate.

    Returns:
        De-duplicated list (subset of input, same order).
    """
    kept: list[dict[str, Any]] = []
    kept_shingles: list[set[str]] = []

    for art in articles:
        text = art.get(text_key, "")
        if not text:
            continue   # skip articles with no text regardless
        s = _shingles(text, shingle_n)
        is_dup = False
        for ks in kept_shingles:
            inter = len(s & ks)
            union = len(s | ks)
            if union > 0 and inter / union > threshold:
                is_dup = True
                break
        if not is_dup:
            kept.append(art)
            kept_shingles.append(s)

    n_removed = len(articles) - len(kept)
    if n_removed:
        logger.debug(f"Deduplication removed {n_removed}/{len(articles)} articles")

    return kept
