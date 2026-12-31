"""Monte Carlo estimators for one-step EVPI and computational regret.

Important coupling rule: ``q_by_world`` used to evaluate a selected policy must
come from worlds independent of the planner's internal posterior/model draws
that selected the actions. The API cannot prove that independence; callers must
preserve and document separate RNG streams / sample ledgers.
"""
from __future__ import annotations
import numpy as np


def _validate_q(q_by_world, *, min_rows=2):
    q = np.asarray(q_by_world, dtype=float)
    if q.ndim != 2 or q.shape[0] < min_rows or q.shape[1] < 2 or not np.isfinite(q).all():
        raise ValueError(f'q_by_world must be finite [worlds, actions] with >= {min_rows} worlds and >=2 actions')
    return q


def estimate_evpi(q_by_world):
    """Estimate EVPI from posterior-world action values."""
    q = _validate_q(q_by_world)
    return float(np.mean(np.max(q, axis=1)) - np.max(np.mean(q, axis=0)))


def estimate_rcomp(q_by_world, selected_actions):
    """Estimate policy gap using independently sampled evaluation worlds.

    ``selected_actions`` must be sampled from the policy's action distribution
    at the public decision state, independently of the evaluation-world rows.
    Reusing the planner's posterior samples here generally induces selection
    coupling and does not estimate the population computational gap.
    """
    q = _validate_q(q_by_world)
    a = np.asarray(selected_actions, dtype=int)
    if a.ndim != 1 or len(a) != q.shape[0] or np.any(a < 0) or np.any(a >= q.shape[1]):
        raise ValueError('one valid independently sampled policy action per evaluation world required')
    bayes = float(np.max(np.mean(q, axis=0)))
    achieved = float(np.mean(q[np.arange(len(a)), a]))
    return bayes - achieved


def estimate_total_regret(q_by_world, selected_actions):
    """Estimate perfect-information regret on independent evaluation worlds."""
    q = _validate_q(q_by_world)
    a = np.asarray(selected_actions, dtype=int)
    if a.ndim != 1 or len(a) != q.shape[0] or np.any(a < 0) or np.any(a >= q.shape[1]):
        raise ValueError('one valid independently sampled policy action per evaluation world required')
    return float(np.mean(np.max(q, axis=1) - q[np.arange(len(a)), a]))


def estimate_marginal_reduction(before: float, after_values, *, component: str):
    vals = np.asarray(after_values, dtype=float)
    if (component not in ('evpi', 'rcomp') or vals.ndim != 1 or vals.size < 1
            or not np.isfinite(before) or not np.isfinite(vals).all()):
        raise ValueError('invalid component, before value, or after-values')
    return float(before - vals.mean())
