"""
src/data/fakenewsnet_loader.py

Load and unify the FakeNewsNet PolitiFact CSV files into a single
DataFrame with columns:
  claim_id, claim_text, label (0=fake,1=real), news_url, date

Source: https://github.com/KaiDMML/FakeNewsNet
Files expected:
  data/raw/politifact_real.csv
  data/raw/politifact_fake.csv
  OR a single combined data/raw/fakenewsnet_politifact.csv

Each raw CSV has columns: id, news_url, title, real (0 or 1).
The 'title' field is used as claim_text.
"""
from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd

from src.utils.logging_utils import get_logger

logger = get_logger(__name__)

RAW_DIR = Path("data/raw")
COMBINED_CSV = RAW_DIR / "fakenewsnet_politifact.csv"
REAL_CSV = RAW_DIR / "politifact_real.csv"
FAKE_CSV = RAW_DIR / "politifact_fake.csv"

STOPWORDS = {
    "the", "a", "an", "is", "are", "was", "were", "be", "been", "being",
    "have", "has", "had", "do", "does", "did", "will", "would", "could",
    "should", "may", "might", "that", "this", "these", "those", "and",
    "or", "but", "in", "on", "at", "to", "of", "for", "with", "by", "from",
    "it", "its", "he", "she", "they", "we", "you", "i", "said", "says",
    "who", "what", "when", "where", "why", "how",
}


def _clean_text(text: str) -> str:
    if not isinstance(text, str):
        return ""
    text = re.sub(r"\s+", " ", text).strip()
    return text


def extract_date_from_url(url: str | None) -> str | None:
    """
    Extract publication date from Wayback URLs, PolitiFact URLs, or standard date paths.
    Returns ISO date string 'YYYY-MM-DD' or None.
    """
    if not isinstance(url, str) or not url:
        return None

    # 1. Wayback Machine timestamp: /web/YYYYMMDDHHMMSS/
    m = re.search(r"/web/(\d{4})(\d{2})(\d{2})\d{0,6}/", url)
    if m:
        try:
            year, month, day = int(m.group(1)), int(m.group(2)), int(m.group(3))
            if 1990 <= year <= 2025 and 1 <= month <= 12 and 1 <= day <= 31:
                return f"{year:04d}-{month:02d}-{day:02d}"
        except Exception:
            pass

    # 2. PolitiFact or WordPress date path: /YYYY/mon/DD/ or /YYYY/MM/DD/
    m = re.search(
        r"/(\d{4})/(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|\d{2})/(\d{1,2})/",
        url,
        re.IGNORECASE,
    )
    if m:
        try:
            year = int(m.group(1))
            mstr = m.group(2).lower()
            day = int(m.group(3))
            month_map = {
                "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
                "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
            }
            month = month_map.get(mstr, int(mstr) if mstr.isdigit() else None)
            if month and 1990 <= year <= 2025 and 1 <= month <= 12 and 1 <= day <= 31:
                return f"{year:04d}-{month:02d}-{day:02d}"
        except Exception:
            pass

    # 3. Path with /YYYY/MM/
    m = re.search(r"/(\d{4})/(\d{2})/", url)
    if m:
        try:
            year, month = int(m.group(1)), int(m.group(2))
            if 1990 <= year <= 2025 and 1 <= month <= 12:
                return f"{year:04d}-{month:02d}-01"
        except Exception:
            pass

    return None


def extract_date_from_tweets(tweet_ids_str: str | None) -> str | None:
    """
    Extract earliest timestamp from Twitter snowflake IDs.
    Twitter snowflake formula: (tweet_id >> 22) + 1288834974657 (ms since epoch).
    """
    if not isinstance(tweet_ids_str, str) or not tweet_ids_str:
        return None
    tids = tweet_ids_str.strip().split()
    if not tids:
        return None

    valid_dates = []
    for tid in tids:
        try:
            val = int(tid)
            if val > 100000000000:  # snowflake ID era (late 2010+)
                ts_ms = (val >> 22) + 1288834974657
                dt = datetime.fromtimestamp(ts_ms / 1000.0, timezone.utc)
                if 2008 <= dt.year <= 2025:
                    valid_dates.append(dt)
        except Exception:
            pass

    if valid_dates:
        earliest = min(valid_dates)
        return earliest.strftime("%Y-%m-%d")
    return None


def count_meaningful_tokens(text: str) -> int:
    """Count non-stopword tokens of length > 2."""
    if not isinstance(text, str):
        return 0
    words = re.sub(r"[^a-zA-Z0-9\s]", " ", text).split()
    return len([w for w in words if w.lower() not in STOPWORDS and len(w) > 2])


def load_politifact() -> pd.DataFrame:
    """
    Returns a unified DataFrame with columns:
        claim_id     (str)
        claim_text   (str)
        label        (int: 1=credible/real, 0=not credible/fake)
        news_url     (str)
        date         (str | None: YYYY-MM-DD)
        token_count  (int)
        usable_query (bool: True if token_count >= 5)
    """
    if COMBINED_CSV.exists():
        logger.info(f"Loading combined CSV: {COMBINED_CSV}")
        df = pd.read_csv(COMBINED_CSV, dtype=str)
        df.columns = [c.strip().lower() for c in df.columns]
        if "real" not in df.columns and "label" in df.columns:
            df = df.rename(columns={"label": "real"})
    elif REAL_CSV.exists() and FAKE_CSV.exists():
        logger.info("Loading separate real/fake CSVs")
        real_df = pd.read_csv(REAL_CSV, dtype=str)
        real_df["real"] = "1"
        fake_df = pd.read_csv(FAKE_CSV, dtype=str)
        fake_df["real"] = "0"
        df = pd.concat([real_df, fake_df], ignore_index=True)
        df.columns = [c.strip().lower() for c in df.columns]
    else:
        raise FileNotFoundError(
            f"FakeNewsNet CSVs not found. Expected:\n"
            f"  {COMBINED_CSV}\n  OR  {REAL_CSV} + {FAKE_CSV}"
        )

    # Map to canonical schema
    id_col   = next((c for c in df.columns if c in ("id", "claim_id", "news_id")), None)
    text_col = next((c for c in df.columns if c in ("title", "claim_text", "statement")), None)
    url_col  = next((c for c in df.columns if c in ("news_url", "url")), None)
    tw_col   = next((c for c in df.columns if c in ("tweet_ids", "tweets")), None)

    if id_col is None or text_col is None:
        raise ValueError(f"Cannot find required columns in CSV. Found: {list(df.columns)}")

    out = pd.DataFrame()
    out["claim_id"]   = df[id_col].astype(str)
    out["claim_text"] = df[text_col].apply(_clean_text)
    out["label"]      = df["real"].astype(int)
    out["news_url"]   = df[url_col].astype(str) if url_col else ""

    # Date extraction (URL priority, then Tweet IDs)
    url_dates = out["news_url"].apply(extract_date_from_url)
    tweet_dates = df[tw_col].apply(extract_date_from_tweets) if tw_col else pd.Series(None, index=out.index)
    out["date"] = url_dates.combine_first(tweet_dates)

    # Token counting & query usability check (DEC-011)
    out["token_count"]  = out["claim_text"].apply(count_meaningful_tokens)
    out["usable_query"] = out["token_count"] >= 5

    # Drop empty claim texts
    before = len(out)
    out = out[out["claim_text"].str.len() > 0].reset_index(drop=True)
    after = len(out)

    dates_found = out["date"].notna().sum()
    usable_cnt  = out["usable_query"].sum()

    logger.info(
        f"Loaded {after} claims ({before - after} dropped for empty text). "
        f"Real: {(out['label'] == 1).sum()}, Fake: {(out['label'] == 0).sum()}. "
        f"Dates extracted: {dates_found}/{after} ({dates_found/after*100:.1f}%). "
        f"Usable queries (>=5 tokens): {usable_cnt}/{after} ({usable_cnt/after*100:.1f}%)"
    )
    return out

