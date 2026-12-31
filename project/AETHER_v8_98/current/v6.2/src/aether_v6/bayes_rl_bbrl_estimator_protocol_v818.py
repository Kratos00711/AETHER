"""Finite-sample BBRL evaluation protocol (v8.18), transcribed from paper §3.2."""
from __future__ import annotations
SCHEMA = "aether.bbrl.estimator_protocol.v818"
PAPER = "https://doi.org/10.1371/journal.pone.0157088"

def build_estimator_protocol(n_mdps: int, horizon: int, discount_factor: float, reward_abs_bound: float, epsilon: float = 0.01):
    if isinstance(n_mdps, bool) or not isinstance(n_mdps, int) or n_mdps < 1: raise ValueError("n_mdps must be a positive integer")
    if isinstance(horizon, bool) or not isinstance(horizon, int) or horizon < 1: raise ValueError("horizon must be a positive integer")
    if not 0.0 <= discount_factor < 1.0: raise ValueError("discount_factor must be in [0, 1)")
    if reward_abs_bound < 0: raise ValueError("reward_abs_bound must be non-negative")
    if not 0 < epsilon: raise ValueError("epsilon must be positive")
    return {"schema": SCHEMA, "source": PAPER, "source_section": "3.2",
      "steps": ["train agent offline on prior distribution", "sample N MDPs from test distribution", "sample one trajectory per MDP", "truncate each trajectory after T steps", "compute empirical average across the N MDP-level returns"],
      "n_mdps": n_mdps, "trajectories_per_mdp": 1, "horizon": horizon, "discount_factor": discount_factor,
      "trajectory_return": "G_T = sum_{t=0}^{T-1} gamma^t r_t",
      "empirical_mean": "R_hat = (1/N) * sum_i G_T^(i)",
      "tail_bound_note": "For |r_t| <= R_abs and 0 <= gamma < 1, the omitted infinite tail is bounded by R_abs * gamma^T / (1-gamma); this is a conservative mathematical bound, not a claim that the paper's OCR-rendered equation was recovered.",
      "conservative_tail_bound": (reward_abs_bound * (discount_factor ** horizon) / (1.0-discount_factor)) if discount_factor else 0.0,
      "epsilon_target": epsilon, "paper_uses_epsilon": 0.01,
      "confidence_reporting": "paper reports empirical mean and standard deviation and a 95% confidence interval; exact displayed equation should be checked against typeset PDF before implementation of inferential reporting",
      "selection_test": "paired sampled Z-test at 95% confidence, detailed in supporting information S3",
      "scope_limits": ["one trajectory per MDP does not estimate within-MDP trajectory variance", "N must be interpreted as number of sampled MDPs", "do not replace paired test with independent unpaired test without justification"]}
