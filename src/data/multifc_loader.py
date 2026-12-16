"""
src/data/multifc_loader.py

Data loader for the MultiFC benchmark (Augenstein et al., EMNLP 2019).
Supports the full 26-portal dataset as well as standard portal subsets:
  - 'pomt': PolitiFact Truth-O-Meter (13,581 claims)
  - 'snes': Snopes (5,069 claims)
  - 'all':  Full Multi-Domain corpus (34,842 claims across 26 portals)

Preserves:
  - Official Train (27,871), Dev (3,484), Test (3,487) splits
  - Original fact-checker veracity labels and explicit binary mapping
  - Pre-retrieved evidence snippets with ranking, text, titles, URLs, and domains
  - Timestamps with explicit missing indicators (no synthetic timestamps)
"""
from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any, Literal
from urllib.parse import urlparse
import pandas as pd
from dateutil import parser as date_parser

from src.utils.logging_utils import get_logger

logger = get_logger(__name__)

MULTIFC_DIR = Path("data/raw/multifc/multi_fc_publicdata")
SNIPPETS_DIR = MULTIFC_DIR / "snippets"

CLAIM_COLS = [
    "claimID", "claim", "label", "claimURL", "reason", "categories",
    "speaker", "checker", "tags", "article_title", "publish_date", "climate", "entities"
]

LABEL_MAPPING_POLITIFACT = {
    "true": 1,
    "mostly true": 1,
    "mostly-true": 1,
    "half-true": None,    # ambiguous / borderline
    "half true": None,
    "mostly false": 0,
    "mostly-false": 0,
    "false": 0,
    "pants on fire!": 0,
    "pants on fire": 0,
}

LABEL_MAPPING_SNOPES = {
    "true": 1,
    "mostly true": 1,
    "mixture": None,
    "unproven": None,
    "mostly false": 0,
    "false": 0,
    "legend": 0,
    "scam": 0,
    "fiction!": 0,
}

LABEL_MAPPING_GENERAL = {
    "true": 1,
    "truth!": 1,
    "mostly true": 1,
    "mostly-true": 1,
    "correct": 1,
    "verified": 1,
    "accurate": 1,
    "false": 0,
    "fiction!": 0,
    "mostly false": 0,
    "mostly-false": 0,
    "pants on fire!": 0,
    "pants on fire": 0,
    "fake": 0,
    "incorrect": 0,
    "untrue": 0,
    "hoax": 0,
    "scam": 0,
    "facebook scams": 0,
}

# In-memory snippet cache to ensure sub-second loads
_SNIPPET_CACHE: dict[str, list[dict[str, Any]]] = {}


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


def _parse_iso_date(date_str: str | None) -> str | None:
    """Parse date string into ISO 8601 YYYY-MM-DD using fast-path regex, with dateutil fallback."""
    if not isinstance(date_str, str) or not date_str.strip():
        return None
    s = date_str.strip()
    # Fast path 1: YYYY-MM-DD
    if len(s) >= 10 and s[4] == '-' and s[7] == '-' and s[:4].isdigit():
        return s[:10]
    # Fast path 2: YYYY/MM/DD
    if len(s) >= 10 and s[4] == '/' and s[7] == '/' and s[:4].isdigit():
        return f"{s[:4]}-{s[5:7]}-{s[8:10]}"
    # Fallback to dateutil only for rare text formats
    try:
        dt = date_parser.parse(s, fuzzy=False)
        if 1990 <= dt.year <= 2025:
            return dt.strftime("%Y-%m-%d")
    except Exception:
        pass
    return None


def map_label(original_label: str | None, portal: str = "all") -> int | None:
    """
    Map raw label string to binary credibility label:
      1 = Credible
      0 = Non-Credible
      None = Ambiguous / Unmapped
    """
    if not isinstance(original_label, str):
        return None
    norm = original_label.strip().lower()

    if portal == "pomt":
        return LABEL_MAPPING_POLITIFACT.get(norm)
    elif portal == "snes":
        return LABEL_MAPPING_SNOPES.get(norm)
    else:
        if norm in LABEL_MAPPING_POLITIFACT:
            return LABEL_MAPPING_POLITIFACT[norm]
        if norm in LABEL_MAPPING_SNOPES:
            return LABEL_MAPPING_SNOPES[norm]
        return LABEL_MAPPING_GENERAL.get(norm)


def load_snippets_for_claim(claim_id: str) -> list[dict[str, Any]]:
    """
    Load pre-retrieved evidence snippets for a specific claim with in-memory caching.
    Returns list of dicts:
      [{"rank": int, "title": str, "text": str, "url": str, "domain": str, "seendate_iso": None}, ...]
    """
    if claim_id in _SNIPPET_CACHE:
        return _SNIPPET_CACHE[claim_id]

    snippet_file = SNIPPETS_DIR / claim_id
    if not snippet_file.exists():
        _SNIPPET_CACHE[claim_id] = []
        return []

    evidence = []
    try:
        with open(snippet_file, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                parts = line.strip().split("\t")
                if len(parts) < 4:
                    continue
                rank_str, title, snippet_text, url = parts[0], parts[1], parts[2], parts[3]
                try:
                    rank = int(rank_str)
                except ValueError:
                    rank = len(evidence) + 1

                domain = _parse_domain(url)
                full_text = f"{title}. {snippet_text}".strip() if title else snippet_text.strip()

                evidence.append({
                    "rank":          rank,
                    "title":         title.strip(),
                    "snippet":       snippet_text.strip(),
                    "text":          full_text,
                    "url":           url.strip(),
                    "domain":        domain,
                    "seendate_iso":  None,
                })
    except Exception as e:
        logger.warning(f"Error reading snippets for {claim_id}: {e}")

    evidence_sorted = sorted(evidence, key=lambda x: x["rank"])
    _SNIPPET_CACHE[claim_id] = evidence_sorted
    return evidence_sorted


def load_multifc_split(
    split: Literal["train", "dev", "test"],
    portal: str = "all",
    filter_ambiguous: bool = True,
    min_evidence: int = 1,
    max_claims: int | None = None,
) -> list[dict[str, Any]]:
    """
    Load a standardized split of the MultiFC dataset.

    Args:
        split: 'train', 'dev', or 'test'
        portal: 'all', 'pomt' (PolitiFact), or 'snes' (Snopes)
        filter_ambiguous: If True, exclude claims whose binary mapped label is None (e.g. half-true)
        min_evidence: Minimum number of evidence snippets required (default: 1)
        max_claims: Optional limit on number of claims to load (for fast validation)

    Returns:
        List of structured claim dicts
    """
    tsv_file = MULTIFC_DIR / f"{split}.tsv"
    if not tsv_file.exists():
        raise FileNotFoundError(f"MultiFC split file not found: {tsv_file}")

    df = pd.read_csv(tsv_file, sep="\t", header=None, names=CLAIM_COLS, dtype=str)

    if portal == "pomt":
        df = df[df["checker"].str.lower().str.contains("politifact", na=False) | df["claimID"].str.startswith("pomt")].copy()
    elif portal == "snes":
        df = df[df["checker"].str.lower().str.contains("snopes", na=False) | df["claimID"].str.startswith("snes")].copy()

    records = []
    for _, row in df.iterrows():
        if max_claims is not None and len(records) >= max_claims:
            break

        cid = str(row["claimID"]).strip()
        claim_text = str(row["claim"]).strip() if pd.notna(row["claim"]) else ""
        if not claim_text:
            continue

        orig_label = str(row["label"]).strip() if pd.notna(row["label"]) else ""
        binary_label = map_label(orig_label, portal)

        if filter_ambiguous and split != "test" and binary_label is None:
            continue

        anchor_date = _parse_iso_date(str(row["publish_date"])) if pd.notna(row["publish_date"]) else None
        articles = load_snippets_for_claim(cid)

        if len(articles) < min_evidence and split != "test":
            continue

        split_tag = "multi_source" if len(articles) >= 2 else "A0_only"

        records.append({
            "claim_id":        cid,
            "claim_text":      claim_text,
            "label":           binary_label,
            "original_label":  orig_label,
            "anchor_date_iso": anchor_date,
            "checker":         str(row["checker"]).strip() if pd.notna(row["checker"]) else "",
            "speaker":         str(row["speaker"]).strip() if pd.notna(row["speaker"]) else None,
            "articles":        articles,
            "n_evidence":      len(articles),
            "split_tag":       split_tag,
        })

    logger.info(f"Loaded MultiFC {split} (portal={portal}): {len(records)} claims")
    return records
