"""
src/data/text_extractor.py

Extract full article text from a URL.
Primary: trafilatura
Fallback for 404/dead URLs: Wayback Machine CDX API

Spec reference: algorithm_spec.md §3.2 Stage 1, §13 pseudocode
"""
from __future__ import annotations

import time
from urllib.error import URLError

import requests
import trafilatura

from src.utils.logging_utils import get_logger

logger = get_logger(__name__)

TRAFILATURA_TIMEOUT = 20    # seconds
WAYBACK_CDX_ENDPOINT = "http://web.archive.org/cdx/search/cdx"
WAYBACK_FETCH_PREFIX = "https://web.archive.org/web/"
WAYBACK_TIMEOUT = 25
WAYBACK_DELAY   = 0.5       # be polite to archive.org


def fetch_text_trafilatura(url: str) -> tuple[str, str]:
    """
    Fetch and extract article text using trafilatura.

    Returns:
        (text, status) where status is 'ok', 'empty', or 'failed'.
    """
    try:
        downloaded = trafilatura.fetch_url(url, no_ssl=False)
        if not downloaded:
            return "", "failed"
        text = trafilatura.extract(
            downloaded,
            include_comments=False,
            include_tables=False,
            favor_recall=True,
        )
        if not text or len(text.strip()) < 100:
            return "", "empty"
        return text.strip(), "ok"
    except Exception as e:
        logger.debug(f"trafilatura error for {url}: {e}")
        return "", "failed"


def find_wayback_url(url: str) -> str | None:
    """
    Query Wayback CDX API to find the nearest archived snapshot of a URL.
    Returns the archived URL string, or None if not found.
    """
    try:
        resp = requests.get(
            WAYBACK_CDX_ENDPOINT,
            params={
                "url": url,
                "output": "json",
                "limit": 1,
                "fl": "timestamp,statuscode",
                "filter": "statuscode:200",
            },
            timeout=15,
        )
        resp.raise_for_status()
        data = resp.json()
        if data and len(data) > 1:   # first row is header
            timestamp = data[1][0]   # e.g. "20230415123456"
            archived_url = f"{WAYBACK_FETCH_PREFIX}{timestamp}/{url}"
            time.sleep(WAYBACK_DELAY)
            return archived_url
    except Exception as e:
        logger.debug(f"Wayback CDX lookup failed for {url}: {e}")
    return None


def extract_text(url: str, try_wayback: bool = True) -> dict:
    """
    Extract article text from a URL, with optional Wayback fallback.

    Returns a dict:
        text        (str)   — extracted body text, or ""
        source_url  (str)   — final URL used (may be wayback URL)
        status      (str)   — 'ok', 'empty', 'failed', 'wayback_ok', 'wayback_failed'
    """
    text, status = fetch_text_trafilatura(url)

    if status == "ok":
        return {"text": text, "source_url": url, "status": "ok"}

    # Primary failed — try Wayback if enabled
    if try_wayback:
        logger.debug(f"Primary extraction failed ({status}), trying Wayback for {url}")
        wb_url = find_wayback_url(url)
        if wb_url:
            text, wb_status = fetch_text_trafilatura(wb_url)
            if wb_status == "ok":
                return {"text": text, "source_url": wb_url, "status": "wayback_ok"}
        return {"text": "", "source_url": url, "status": "wayback_failed"}

    return {"text": "", "source_url": url, "status": status}
