"""
src/utils/reproducibility.py
Set all random seeds for full reproducibility.
"""
import random
import numpy as np
import torch


def set_seed(seed: int = 42) -> None:
    """Set Python, NumPy, and PyTorch seeds."""
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    # Ensure deterministic CUDA ops where possible
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False
