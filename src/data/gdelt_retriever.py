"""
src/data/gdelt_retriever.py

Query the GDELT DOC 2.0 API for news articles related to a claim.
Spec reference: algorithm_spec.md §3.1, §3.2 Stage 1

GDELT DOC 2.0 endpoint:
  https://api.gdeltproject.org/api/v2/doc/doc
  ?query=<keywords>&mode=artlist&format=json
  &maxrecords=250&startdatetime=<YYYYMMDDHHMMSS>&enddatetime=<YYYYMMDDHHMMSS>

Returns article metadata: url, title, seendate, domain, language.
Full text must be fetched separately (see text_extractor.py).
"""
from __future__ import annotations

import time
import re
from datetime import datetime, timedelta, timezone
from typing import Any

import requests

from src.utils.logging_utils import get_logger

logger = get_logger(__name__)

GDELT_ENDPOINT = "https://api.gdeltproject.org/api/v2/doc/doc"
TIME_WINDOW_DAYS = 14      # ΔT default — overridden by config
MAX_RECORDS = 250
MIN_DELAY_SECONDS = 3.0    # seconds between requests (DEC-011)
MAX_RETRIES = 3
INITIAL_BACKOFF = 5.0      # initial retry backoff in seconds
REQUEST_TIMEOUT = 25       # seconds


def _parse_gdelt_date(seendate: str) -> str | None:
    """Convert GDELT seendate '20230415T123000Z' to ISO 8601 string."""
    try:
        dt = datetime.strptime(seendate, "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
        return dt.isoformat()
    except (ValueError, TypeError):
        return None


def _extract_keywords(claim_text: str, max_words: int = 8) -> str:
    """Extract the most informative words from a claim for GDELT query."""
    stopwords = {
        "the","a","an","is","are","was","were","be","been","being",
        "have","has","had","do","does","did","will","would","could",
        "should","may","might","that","this","these","those","and",
        "or","but","in","on","at","to","of","for","with","by","from",
        "it","its","he","she","they","we","you","i","said","says",
        "who","what","when","where","why","how",
    }
    words = re.sub(r"[^a-zA-Z0-9\s]", " ", claim_text).split()
    keywords = [w for w in words if w.lower() not in stopwords and len(w) > 2]
    return " ".join(keywords[:max_words])


def retrieve_gdelt(
    claim_text: str,
    anchor_date_iso: str | None,
    time_window_days: int = TIME_WINDOW_DAYS,
    max_records: int = MAX_RECORDS,
    language: str = "English",
    min_delay: float = MIN_DELAY_SECONDS,
    max_retries: int = MAX_RETRIES,
) -> list[dict[str, Any]]:
    """
    Query GDELT DOC 2.0 API and return a list of article metadata dicts.

    Each dict has keys: url, title, seendate_iso, domain, language, query_keywords.

    Args:
        claim_text: The PolitiFact claim statement.
        anchor_date_iso: ISO 8601 date string (YYYY-MM-DD or full ISO) for anchor date.
                         If None, queries GDELT with NO date filter (no start/end datetime).
        time_window_days: Number of days either side of anchor to search.
        max_records: Maximum articles to request from GDELT.
        language: Language filter (default: English).
        min_delay: Minimum sleep time after request.
        max_retries: Number of retry attempts on 429 or timeout.

    Returns:
        List of article metadata dicts (possibly empty on failure).
    """
    keywords = _extract_keywords(claim_text)
    if not keywords:
        logger.warning(f"No usable keywords extracted from: {claim_text[:80]}")
        return []

    params: dict[str, Any] = {
        "query":      f"{keywords} sourcelang:{language}",
        "mode":       "artlist",
        "format":     "json",
        "maxrecords": max_records,
    }

    # Build date range ONLY if anchor_date_iso is provided (DEC-011)
    if anchor_date_iso:
        try:
            anchor_dt = datetime.fromisoformat(anchor_date_iso.replace("Z", "+00:00"))
        except ValueError:
            try:
                anchor_dt = datetime.strptime(anchor_date_iso[:10], "%Y-%m-%d").replace(
                    tzinfo=timezone.utc
                )
            except ValueError:
                anchor_dt = None

        if anchor_dt is not None:
            start_dt = anchor_dt - timedelta(days=time_window_days)
            end_dt   = anchor_dt + timedelta(days=time_window_days)
            params["startdatetime"] = start_dt.strftime("%Y%m%d%H%M%S")
            params["enddatetime"]   = end_dt.strftime("%Y%m%d%H%M%S")
            logger.debug(f"GDELT query with dates: {params['query']!r} [{params['startdatetime']}→{params['enddatetime']}]")
        else:
            logger.debug(f"GDELT query without dates (unparseable date): {params['query']!r}")
    else:
        logger.debug(f"GDELT query without dates (no anchor date): {params['query']!r}")

    data = None
    backoff = INITIAL_BACKOFF

    for attempt in range(1, max_retries + 1):
        try:
            response = requests.get(
                GDELT_ENDPOINT, params=params, timeout=REQUEST_TIMEOUT
            )
            if response.status_code == 429:
                logger.warning(
                    f"GDELT 429 Too Many Requests (attempt {attempt}/{max_retries}). "
                    f"Backing off for {backoff:.1f}s..."
                )
                time.sleep(backoff)
                backoff *= 2.0
                continue

            response.raise_for_status()
            data = response.json()
            break
        except requests.exceptions.Timeout:
            logger.warning(
                f"GDELT timeout (attempt {attempt}/{max_retries}) for: {claim_text[:60]}. "
                f"Backing off {backoff:.1f}s..."
            )
            time.sleep(backoff)
            backoff *= 2.0
        except requests.exceptions.RequestException as e:
            logger.warning(f"GDELT request exception: {e}")
            break
        except ValueError:
            logger.warning("GDELT returned non-JSON response")
            break

    # Polite rate limiting between successful/unsuccessful requests
    time.sleep(min_delay)

    if not data:
        return []

    articles = data.get("articles", [])
    if not articles:
        logger.debug(f"GDELT returned 0 articles for: {keywords!r}")
        return []

    results = []
    for art in articles:
        url = art.get("url", "").strip()
        if not url:
            continue
        results.append({
            "url":            url,
            "title":          art.get("title", ""),
            "seendate_iso":   _parse_gdelt_date(art.get("seendate", "")),
            "domain":         art.get("domain", ""),
            "language":       art.get("language", ""),
            "query_keywords": keywords,
        })

    logger.debug(f"GDELT returned {len(results)} articles for: {keywords[:30]!r}")
    return results

