"""
src/data/emergent_loader.py

Data loader for the Emergent benchmark (Ferreira & Vlachos, NAACL 2016).
Used as a secondary validation dataset for testing event-level multi-source
stance conflict (for/against/observing) and cross-outlet syndication.

Preserves:
  - Exact claimId grouping (300 rumor claims, 2,595 articles)
  - Original claimTruth labels and stance annotations per article headline
  - Article URLs, publisher domains, and multi-article evidence lists
"""
from __future__ import annotations

from pathlib import Path
from typing import Any
from urllib.parse import urlparse
import pandas as pd

from src.utils.logging_utils import get_logger

logger = get_logger(__name__)

EMERGENT_CSV = Path("data/raw/emergent/emergent.csv")

LABEL_MAPPING_EMERGENT = {
    "true": 1,
    "false": 0,
    "unknown": None,   # unverified / ambiguous
}


def _parse_domain(url: str | None) -> str:
    """Extract clean lowercased domain from URL."""
    if not isinstance(url, str) or not url.strip():
        return ""
    try:
        parsed = urlparse(url.strip())
        netloc = parsed.netloc.lower()
        if netloc.startswith("www."):
            netloc = netloc[4:]
        return netloc
    except Exception:
        return ""


def load_emergent(
    filter_unknown: bool = False,
    min_evidence: int = 1,
) -> list[dict[str, Any]]:
    """
    Load the Emergent dataset into structured claim records with associated multi-article evidence.

    Args:
        filter_unknown: If True, exclude claims whose veracity is 'unknown'.
        min_evidence: Minimum number of associated articles required per claim.

    Returns:
        List of structured claim dicts:
          {
            "claim_id": str,
            "claim_text": str,
            "label": int | None,
            "original_label": str,
            "anchor_date_iso": None,
            "articles": list[dict],
            "n_evidence": int,
            "split_tag": str,  # 'multi_source' or 'A0_only'
          }
    """
    if not EMERGENT_CSV.exists():
        raise FileNotFoundError(f"Emergent CSV not found: {EMERGENT_CSV}")

    df = pd.read_csv(EMERGENT_CSV)

    claims = []
    grouped = df.groupby("claimId")

    for cid, group in grouped:
        claim_text = str(group["claimHeadline"].iloc[0]).strip()
        orig_truth = str(group["claimTruth"].iloc[0]).strip().lower()
        binary_label = LABEL_MAPPING_EMERGENT.get(orig_truth)

        if filter_unknown and binary_label is None:
            continue

        articles = []
        for idx, (_, row) in enumerate(group.iterrows(), start=1):
            art_headline = str(row["articleHeadline"]).strip() if pd.notna(row["articleHeadline"]) else ""
            if not art_headline:
                continue

            art_url = str(row["url"]).strip() if pd.notna(row["url"]) else ""
            domain = _parse_domain(art_url) if art_url else str(row.get("source", "")).strip().lower()
            stance = str(row.get("articleHeadlineStance", "observing")).strip().lower()

            articles.append({
                "rank":          idx,
                "title":         art_headline,
                "text":          art_headline,
                "url":           art_url,
                "domain":        domain,
                "stance":        stance,
                "seendate_iso":  None,
            })

        if len(articles) < min_evidence:
            continue

        split_tag = "multi_source" if len(articles) >= 2 else "A0_only"

        claims.append({
            "claim_id":        f"emergent-{cid}",
            "claim_text":      claim_text,
            "label":           binary_label,
            "original_label":  orig_truth,
            "anchor_date_iso": None,
            "articles":        articles,
            "n_evidence":      len(articles),
            "split_tag":       split_tag,
        })

    logger.info(f"Loaded Emergent dataset: {len(claims)} claims ({sum(len(c['articles']) for c in claims)} articles)")
    return claims
