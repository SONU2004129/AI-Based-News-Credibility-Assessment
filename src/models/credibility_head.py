"""
src/models/credibility_head.py

M6: Credibility Scoring Head
  - Two-layer MLP: z → sigmoid output ŷ ∈ [0,1]
  - Uncertainty estimation u = λ1·κ_c + λ2·(1 - |2ŷ-1|)

Spec reference: algorithm_spec.md §8.1, §8.2, §9.4
"""
from __future__ import annotations

import torch
import torch.nn as nn

D_H_FULL = 768 * 2 + 3   # 1539: for A1–A5
D_H_A0   = 768            # for A0 (claim-only)
D_HIDDEN  = 256            # d_hidden per spec §11

LAMBDA_1 = 0.6   # contradiction uncertainty weight
LAMBDA_2 = 0.4   # entropy uncertainty weight


class CredibilityMLP(nn.Module):
    """
    Two-layer MLP for credibility scoring.

    Architecture (spec §8.1):
        W1: (D_IN, D_HIDDEN)
        GELU
        W2: (D_HIDDEN, 1)
        sigmoid

    Trainable for all ablations (only the MLP head; encoder frozen per C-4).
    """

    def __init__(self, input_dim: int = D_H_FULL, hidden_dim: int = D_HIDDEN):
        super().__init__()
        self.input_dim  = input_dim
        self.hidden_dim = hidden_dim
        self.W1 = nn.Linear(input_dim, hidden_dim)
        self.W2 = nn.Linear(hidden_dim, 1)
        self.act = nn.GELU()
        self.sig = nn.Sigmoid()

        # Weight initialization (Xavier for stability)
        nn.init.xavier_uniform_(self.W1.weight)
        nn.init.xavier_uniform_(self.W2.weight)
        nn.init.zeros_(self.W1.bias)
        nn.init.zeros_(self.W2.bias)

    def forward(self, z: torch.Tensor) -> torch.Tensor:
        """
        z: (batch, input_dim) → ŷ: (batch,)
        """
        h = self.act(self.W1(z))
        logit = self.W2(h).squeeze(-1)   # (batch,)
        return self.sig(logit)

    def predict_logit(self, z: torch.Tensor) -> torch.Tensor:
        """Return pre-sigmoid logit (needed for temperature scaling)."""
        h = self.act(self.W1(z))
        return self.W2(h).squeeze(-1)


def compute_uncertainty(
    y_hat: float,
    kappa_c: float,
    lambda_1: float = LAMBDA_1,
    lambda_2: float = LAMBDA_2,
) -> float:
    """
    Uncertainty estimate u = λ1·κ_c + λ2·(1 - |2ŷ-1|) ∈ [0,1]

    λ1 + λ2 = 1 is enforced by the default values.
    u ∈ [0,1] because both components are in [0,1] and weights sum to 1.

    Note: ablations without contradiction (A1, A2, A4) set κ_c=0 when
    computing z but kappa_c may still be passed here; the spec uses κ_c
    from the prediction inputs, not from z construction.
    """
    u_contradiction = float(kappa_c)
    u_entropy       = 1.0 - abs(2.0 * y_hat - 1.0)
    return lambda_1 * u_contradiction + lambda_2 * u_entropy


def compute_L_ind(
    a_tilde: torch.Tensor,   # (N,) — final attention weights
    w_raw: torch.Tensor,     # (N,) — raw independence weights (stop-gradient)
) -> torch.Tensor:
    """
    Independence consistency regularizer (spec §9.3):
        L_ind = (1/N) Σ_i ã_i · (1 - w_i)

    Gradient flows through a_tilde (and thus through r_i and the MLP).
    w_raw is a stop-gradient quantity (heuristic proxy, not learned).

    Used only in A5.
    """
    n = a_tilde.shape[0]
    if n == 0:
        return torch.tensor(0.0, requires_grad=False)
    one_minus_w = 1.0 - w_raw.detach()   # explicit stop-gradient
    return (a_tilde * one_minus_w).mean()
