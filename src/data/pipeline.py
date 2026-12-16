"""
src/data/pipeline.py

Full M1 Evidence Retrieval pipeline for one claim.
Orchestrates: GDELT → text extraction → BM25 re-rank → temporal filter → top-N → dedup.

Spec reference: algorithm_spec.md §3.1, §3.2, §13 pseudocode

Output per claim saved to:
  data/raw/retrieved/<claim_id>.json          (raw GDELT response)
  data/processed/claims_with_articles/<claim_id>.json  (processed result)
"""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import pandas as pd
from tqdm import tqdm

from src.data.fakenewsnet_loader import load_politifact
from src.data.gdelt_retriever import retrieve_gdelt
from src.data.text_extractor import extract_text
from src.data.bm25_reranker import rerank_articles
from src.data.deduplicator import deduplicate
from src.utils.logging_utils import get_logger, save_json
from src.utils.data_io import save_json as _save_json, load_json, exists

logger = get_logger(__name__)

RAW_RETRIEVED_DIR  = Path("data/raw/retrieved")
PROCESSED_DIR      = Path("data/processed/claims_with_articles")
PILOT_IDS_FILE     = Path("data/splits/pilot_50.json")

# Pipeline hyperparameters (can be overridden)
TIME_WINDOW_DAYS   = 14
TOP_N              = 10
DEDUP_THRESHOLD    = 0.9
MIN_ARTICLES_MULTI = 2    # minimum N for multi-source experiments


def _temporal_filter(
    articles: list[dict],
    anchor_iso: str | None,
    window_days: int = TIME_WINDOW_DAYS,
) -> list[dict]:
    """Keep only articles within ±window_days of anchor_date_iso."""
    if anchor_iso is None:
        return articles   # no anchor → keep all

    try:
        anchor_dt = datetime.fromisoformat(anchor_iso.replace("Z", "+00:00"))
    except ValueError:
        return articles

    cutoff_start = anchor_dt - timedelta(days=window_days)
    cutoff_end   = anchor_dt + timedelta(days=window_days)

    filtered = []
    for art in articles:
        seen = art.get("seendate_iso")
        if seen is None:
            filtered.append(art)   # keep articles with unknown date
            continue
        try:
            art_dt = datetime.fromisoformat(seen)
            if art_dt.tzinfo is None:
                art_dt = art_dt.replace(tzinfo=timezone.utc)
            if cutoff_start <= art_dt <= cutoff_end:
                filtered.append(art)
        except ValueError:
            filtered.append(art)

    return filtered


def process_claim(
    claim_id: str,
    claim_text: str,
    anchor_date_iso: str | None,
    time_window_days: int = TIME_WINDOW_DAYS,
    top_n: int = TOP_N,
    dedup_threshold: float = DEDUP_THRESHOLD,
    skip_if_exists: bool = True,
    token_count: int | None = None,
) -> dict[str, Any]:
    """
    Run the full M1 pipeline for a single claim.

    Returns a processed claim dict:
      claim_id, claim_text, anchor_date_iso, articles (list),
      n_gdelt_raw, n_after_extraction, n_after_filter, n_after_dedup,
      split_tag ('multi_source' or 'A0_only')
    """
    out_path = PROCESSED_DIR / f"{claim_id}.json"

    if skip_if_exists and exists(out_path):
        logger.debug(f"Skipping {claim_id} (already processed)")
        return load_json(out_path)

    # DEC-011: Filter claims with < 5 meaningful non-stopword tokens
    from src.data.fakenewsnet_loader import count_meaningful_tokens
    tc = token_count if token_count is not None else count_meaningful_tokens(claim_text)
    if tc < 5:
        logger.info(f"{claim_id}: Only {tc} meaningful tokens in {claim_text[:40]!r} — marked A0_only without GDELT query")
        result = {
            "claim_id":        claim_id,
            "claim_text":      claim_text,
            "anchor_date_iso": anchor_date_iso,
            "articles":        [],
            "n_gdelt_raw":     0,
            "n_after_extraction": 0,
            "n_after_filter":  0,
            "n_after_dedup":   0,
            "split_tag":       "A0_only",
            "skip_reason":     "insufficient_tokens",
        }
        _save_json(result, out_path)
        return result

    # Step 1: GDELT retrieval
    raw_articles = retrieve_gdelt(
        claim_text, anchor_date_iso, time_window_days=time_window_days
    )
    # Save raw GDELT response
    raw_path = RAW_RETRIEVED_DIR / f"{claim_id}.json"
    _save_json(
        {"claim_id": claim_id, "raw_articles": raw_articles, "n_raw": len(raw_articles)},
        raw_path,
    )
    n_raw = len(raw_articles)

    # Step 2: Text extraction (trafilatura + Wayback fallback)
    articles_with_text = []
    for art in raw_articles:
        result = extract_text(art["url"])
        if result["status"] in ("ok", "wayback_ok") and result["text"]:
            art["text"]       = result["text"]
            art["source_url"] = result["source_url"]
            art["extract_status"] = result["status"]
            articles_with_text.append(art)

    n_extracted = len(articles_with_text)

    # Step 3: Local BM25 re-ranking on extracted texts
    articles_ranked = rerank_articles(claim_text, articles_with_text)

    # Step 4: Temporal filter
    articles_filtered = _temporal_filter(articles_ranked, anchor_date_iso, time_window_days)
    n_filtered = len(articles_filtered)

    # Step 5: Top-N selection
    articles_topn = articles_filtered[:top_n]

    # Step 6: Deduplication
    articles_deduped = deduplicate(articles_topn, threshold=dedup_threshold)
    n_deduped = len(articles_deduped)

    # Sort by timestamp ascending (for independence proxy)
    def _parse_ts(art: dict) -> float:
        seen = art.get("seendate_iso")
        if seen:
            try:
                dt = datetime.fromisoformat(seen)
                return dt.timestamp()
            except ValueError:
                pass
        return 0.0

    articles_sorted = sorted(articles_deduped, key=_parse_ts)

    # Minimum-N policy (spec §6.4)
    split_tag = "multi_source" if n_deduped >= MIN_ARTICLES_MULTI else "A0_only"

    result = {
        "claim_id":        claim_id,
        "claim_text":      claim_text,
        "anchor_date_iso": anchor_date_iso,
        "articles":        articles_sorted,
        "n_gdelt_raw":     n_raw,
        "n_after_extraction": n_extracted,
        "n_after_filter":  n_filtered,
        "n_after_dedup":   n_deduped,
        "split_tag":       split_tag,
    }

    _save_json(result, out_path)
    logger.debug(
        f"{claim_id}: raw={n_raw}, extracted={n_extracted}, "
        f"filtered={n_filtered}, deduped={n_deduped} [{split_tag}]"
    )
    return result


def run_pipeline(
    claims_df: pd.DataFrame,
    time_window_days: int = TIME_WINDOW_DAYS,
    top_n: int = TOP_N,
    dedup_threshold: float = DEDUP_THRESHOLD,
    skip_if_exists: bool = True,
) -> list[dict]:
    """
    Run the M1 pipeline over all claims in the DataFrame.

    Returns list of processed claim dicts.
    """
    results = []
    for _, row in tqdm(claims_df.iterrows(), total=len(claims_df), desc="M1 Retrieval"):
        claim_id   = str(row["claim_id"])
        claim_text = str(row["claim_text"])
        anchor     = row.get("date") or row.get("anchor_date_iso") or None
        if anchor and hasattr(anchor, "isoformat"):
            anchor = anchor.isoformat()
        tc = int(row["token_count"]) if "token_count" in row and pd.notna(row["token_count"]) else None

        result = process_claim(
            claim_id=claim_id,
            claim_text=claim_text,
            anchor_date_iso=str(anchor) if anchor else None,
            time_window_days=time_window_days,
            top_n=top_n,
            dedup_threshold=dedup_threshold,
            skip_if_exists=skip_if_exists,
            token_count=tc,
        )
        results.append(result)
    return results


def compute_retrieval_stats(results: list[dict]) -> dict:
    """Compute and return retrieval statistics for the pilot/full report."""
    import statistics

    total = len(results)
    n_with_any  = sum(1 for r in results if r["n_after_dedup"] > 0)
    n_multi     = sum(1 for r in results if r["split_tag"] == "multi_source")
    articles_counts = [r["n_after_dedup"] for r in results]
    extraction_counts = [r["n_after_extraction"] for r in results]

    stats = {
        "total_claims":             total,
        "claims_with_any_article":  n_with_any,
        "claims_multi_source":      n_multi,
        "claims_a0_only":           total - n_multi,
        "mean_articles_deduped":    round(statistics.mean(articles_counts), 2) if articles_counts else 0,
        "median_articles_deduped":  statistics.median(articles_counts) if articles_counts else 0,
        "mean_articles_extracted":  round(statistics.mean(extraction_counts), 2) if extraction_counts else 0,
        "gate_g1_pass":             (statistics.mean(extraction_counts) >= 2) if extraction_counts else False,
        "gate_g2_pass":             n_multi >= 50,
    }
    return stats


def run_pilot(n_per_class: int = 25, overwrite_existing: bool = True) -> dict:
    """
    Run the 50-claim pilot retrieval.
    Samples n_per_class real and n_per_class fake claims.
    Saves pilot IDs and returns retrieval stats.
    Gate G1: mean full-text articles per claim >= 2.
    """
    from src.utils.reproducibility import set_seed
    set_seed(42)

    logger.info("=== Starting 50-claim pilot retrieval ===")
    df = load_politifact()

    real_claims = df[df["label"] == 1].sample(n=min(n_per_class, (df["label"]==1).sum()), random_state=42)
    fake_claims = df[df["label"] == 0].sample(n=min(n_per_class, (df["label"]==0).sum()), random_state=42)
    
    pilot_df = pd.concat([real_claims, fake_claims]).reset_index(drop=True)
    pilot_ids = pilot_df["claim_id"].tolist()
    _save_json({"pilot_claim_ids": pilot_ids}, PILOT_IDS_FILE)

    if overwrite_existing:
        # Clear out previous failed cache for pilot claims to guarantee fresh retrieval
        for cid in pilot_ids:
            p_out = PROCESSED_DIR / f"{cid}.json"
            r_out = RAW_RETRIEVED_DIR / f"{cid}.json"
            if p_out.exists(): p_out.unlink()
            if r_out.exists(): r_out.unlink()

    results = run_pipeline(pilot_df, skip_if_exists=not overwrite_existing)
    stats   = compute_retrieval_stats(results)

    _save_json(stats, Path("experiments/analysis/retrieval_stats.json"))
    logger.info(f"Pilot stats: {json.dumps(stats, indent=2)}")

    if not stats["gate_g1_pass"]:
        logger.error(
            "GATE G1 FAILED: mean extracted articles per claim < 2. "
            "STOP — report to researcher before full retrieval."
        )
    else:
        logger.info("GATE G1 PASSED: mean extracted articles >= 2")

    return stats

