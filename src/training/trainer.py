"""
src/training/trainer.py

MLP head training loop for all ablation systems A0–A5.
Only the CredibilityMLP head is trained; all encoders are frozen.

Spec reference: algorithm_spec.md §9.1–§9.5, §10.5
"""
from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

import numpy as np
import torch
import torch.nn as nn
from torch.optim import AdamW
from torch.utils.data import DataLoader, TensorDataset

from src.models.credibility_head import CredibilityMLP, compute_L_ind, D_H_FULL, D_H_A0
from src.utils.logging_utils import get_logger
from src.utils.data_io import save_json

logger = get_logger(__name__)

RESULTS_DIR = Path("experiments/results")
LOGS_DIR    = Path("experiments/logs")


class Trainer:
    """
    Trains a CredibilityMLP head on pre-computed z feature vectors.

    Args:
        ablation:     One of A0–A5.
        z_train:      (N_train, D) feature vectors.
        y_train:      (N_train,) labels {0,1}.
        w_raw_train:  (N_train, N_articles) raw independence weights (for A5 L_ind).
                      Pass None for A0–A4b.
        a_tilde_train: (N_train, N_articles) final attention weights (for A5 L_ind).
        z_val, y_val: Validation features and labels.
        nu:           L_ind regularizer weight (default 0.05, used only in A5).
    """

    def __init__(
        self,
        ablation: str,
        z_train: np.ndarray,
        y_train: np.ndarray,
        z_val: np.ndarray,
        y_val: np.ndarray,
        w_raw_train: list[np.ndarray] | None = None,
        a_tilde_train: list[np.ndarray] | None = None,
        lr: float = 1e-4,
        batch_size: int = 16,
        max_epochs: int = 10,
        patience: int = 3,
        nu: float = 0.05,
        seed: int = 42,
        device: str | None = None,
    ):
        self.ablation    = ablation
        self.nu          = nu
        self.max_epochs  = max_epochs
        self.patience    = patience
        self.batch_size  = batch_size
        self.device      = device or ("cuda" if torch.cuda.is_available() else "cpu")

        # Determine MLP input dimension
        input_dim = D_H_A0 if ablation == "A0" else D_H_FULL
        self.model = CredibilityMLP(input_dim=input_dim).to(self.device)
        self.optimizer = AdamW(self.model.parameters(), lr=lr, weight_decay=0.01)
        self.criterion = nn.BCELoss()

        # Convert to tensors
        self.z_train   = torch.tensor(z_train, dtype=torch.float32)
        self.y_train   = torch.tensor(y_train, dtype=torch.float32)
        self.z_val     = torch.tensor(z_val,   dtype=torch.float32).to(self.device)
        self.y_val     = torch.tensor(y_val,   dtype=torch.float32).to(self.device)

        self.w_raw_train    = w_raw_train
        self.a_tilde_train  = a_tilde_train

    def _train_epoch(self, loader: DataLoader, epoch_idx: int) -> float:
        """One training epoch. Returns mean loss."""
        self.model.train()
        total_loss = 0.0
        for batch in loader:
            z_b, y_b, idx_b = batch
            z_b = z_b.to(self.device)
            y_b = y_b.to(self.device)

            y_hat = self.model(z_b)
            mask = (y_b >= 0)
            if mask.any():
                loss_bce = self.criterion(y_hat[mask], y_b[mask])
            else:
                loss_bce = torch.tensor(0.0, device=self.device, requires_grad=True)

            # A5: add L_ind regularizer
            loss = loss_bce
            if self.ablation == "A5" and self.a_tilde_train is not None:
                l_ind_total = torch.tensor(0.0, device=self.device)
                for i, global_idx in enumerate(idx_b):
                    a_t = self.a_tilde_train[global_idx.item()]
                    w_r = self.w_raw_train[global_idx.item()]
                    if len(a_t) > 0:
                        a_t_tensor = torch.tensor(a_t, dtype=torch.float32, device=self.device)
                        w_r_tensor = torch.tensor(w_r, dtype=torch.float32, device=self.device)
                        l_ind_total = l_ind_total + compute_L_ind(a_t_tensor, w_r_tensor)
                loss = loss_bce + self.nu * (l_ind_total / len(idx_b))

            self.optimizer.zero_grad()
            loss.backward()
            self.optimizer.step()
            total_loss += loss.item()

        return total_loss / len(loader)

    def _eval_val(self) -> tuple[float, float]:
        """Evaluate on validation set. Returns (macro_f1, loss)."""
        from sklearn.metrics import f1_score
        self.model.eval()
        with torch.no_grad():
            y_hat = self.model(self.z_val).cpu().numpy()
        y_val_np = self.y_val.cpu().numpy()
        mask = (y_val_np >= 0)
        y_pred = (y_hat[mask] >= 0.5).astype(int)
        y_true = y_val_np[mask].astype(int)
        f1 = float(f1_score(y_true, y_pred, average="macro", zero_division=0))

        loss = float(self.criterion(
            torch.tensor(y_hat[mask]), torch.tensor(y_true, dtype=torch.float32)
        ).item()) if len(y_true) > 0 else 0.0
        return f1, loss

    def train(self) -> dict[str, Any]:
        """
        Full training loop with early stopping on val macro-F1.
        Returns training history dict.
        """
        logger.info(f"Training ablation {self.ablation} on {len(self.z_train)} examples")
        indices = torch.arange(len(self.z_train))
        dataset = TensorDataset(self.z_train, self.y_train, indices)
        loader  = DataLoader(dataset, batch_size=self.batch_size, shuffle=True)

        best_f1      = -1.0
        best_state   = None
        patience_cnt = 0
        history      = []

        for epoch in range(1, self.max_epochs + 1):
            t0        = time.time()
            train_loss = self._train_epoch(loader, epoch)
            val_f1, val_loss = self._eval_val()
            elapsed   = time.time() - t0

            log = {
                "epoch": epoch,
                "train_loss": round(train_loss, 5),
                "val_loss":   round(val_loss, 5),
                "val_macro_f1": round(val_f1, 5),
                "elapsed_s":  round(elapsed, 2),
            }
            history.append(log)
            logger.info(
                f"[{self.ablation}] Epoch {epoch}/{self.max_epochs} | "
                f"train_loss={train_loss:.4f} val_f1={val_f1:.4f}"
            )

            if val_f1 > best_f1:
                best_f1    = val_f1
                best_state = {k: v.clone() for k, v in self.model.state_dict().items()}
                patience_cnt = 0
            else:
                patience_cnt += 1
                if patience_cnt >= self.patience:
                    logger.info(f"Early stopping at epoch {epoch} (patience={self.patience})")
                    break

        # Restore best model
        if best_state is not None:
            self.model.load_state_dict(best_state)

        return {"ablation": self.ablation, "best_val_macro_f1": best_f1, "history": history}

    def save(self, results_dir: Path | None = None) -> Path:
        """Save model checkpoint to experiments/results/<ablation>/model_checkpoint.pt"""
        rdir = (results_dir or RESULTS_DIR) / self.ablation
        rdir.mkdir(parents=True, exist_ok=True)
        ckpt_path = rdir / "model_checkpoint.pt"
        torch.save({
            "ablation":  self.ablation,
            "state_dict": self.model.state_dict(),
            "input_dim":  self.model.input_dim,
            "hidden_dim": self.model.hidden_dim,
        }, ckpt_path)
        logger.info(f"Saved checkpoint: {ckpt_path}")
        return ckpt_path

    def predict(self, z: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """
        Return (y_hat, logits) for feature matrix z.
        y_hat is post-sigmoid; logits are pre-sigmoid (needed for temp scaling).
        """
        self.model.eval()
        z_tensor = torch.tensor(z, dtype=torch.float32).to(self.device)
        with torch.no_grad():
            logits = self.model.predict_logit(z_tensor).cpu().numpy()
        y_hat = 1.0 / (1.0 + np.exp(-logits))   # sigmoid of logits
        return y_hat.astype(np.float32), logits.astype(np.float32)
