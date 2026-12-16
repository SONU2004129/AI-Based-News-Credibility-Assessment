"""
scripts/01_download_dataset.py

Download FakeNewsNet PolitiFact CSVs from GitHub and save to data/raw/.
Run this first before any retrieval steps.

Usage:
    python scripts/01_download_dataset.py

Output:
    data/raw/politifact_real.csv
    data/raw/politifact_fake.csv
"""
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import requests
from src.utils.logging_utils import get_logger

logger = get_logger("download_dataset")

RAW_DIR = Path("data/raw")
RAW_DIR.mkdir(parents=True, exist_ok=True)

GITHUB_BASE = (
    "https://raw.githubusercontent.com/KaiDMML/FakeNewsNet/master/dataset/"
)
FILES = {
    "politifact_real.csv": GITHUB_BASE + "politifact_real.csv",
    "politifact_fake.csv": GITHUB_BASE + "politifact_fake.csv",
}


def download_file(url: str, dest: Path, timeout: int = 60) -> bool:
    logger.info(f"Downloading {url}")
    try:
        r = requests.get(url, timeout=timeout, stream=True)
        r.raise_for_status()
        with open(dest, "wb") as f:
            for chunk in r.iter_content(chunk_size=8192):
                f.write(chunk)
        size_kb = dest.stat().st_size // 1024
        logger.info(f"Saved {dest} ({size_kb} KB)")
        return True
    except Exception as e:
        logger.error(f"Download failed for {url}: {e}")
        return False


def main():
    success = True
    for filename, url in FILES.items():
        dest = RAW_DIR / filename
        if dest.exists():
            logger.info(f"Already exists: {dest} — skipping")
            continue
        if not download_file(url, dest):
            success = False

    if success:
        logger.info("Dataset download complete. Run scripts/02_pilot_retrieval.py next.")
    else:
        logger.error("Some files failed to download. Check network and retry.")
        sys.exit(1)


if __name__ == "__main__":
    main()
