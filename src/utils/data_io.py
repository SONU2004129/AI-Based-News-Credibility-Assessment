"""
src/utils/data_io.py
Unified load/save for JSON and NumPy archives.
Every file I/O in the pipeline goes through here to ensure
consistent encoding and error handling.
"""
import json
from pathlib import Path
import numpy as np


def save_json(data: dict, path: Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False, default=str)


def load_json(path: Path) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_npz(path: Path, **arrays) -> None:
    """Save named NumPy arrays to a compressed .npz archive."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, **arrays)


def load_npz(path: Path) -> dict:
    """Load a .npz archive; returns dict of {name: np.ndarray}."""
    data = np.load(path, allow_pickle=False)
    return {k: data[k] for k in data.files}


def exists(path: Path) -> bool:
    return Path(path).exists()
