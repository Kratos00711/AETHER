"""Finite-sample, tie-robust Hoeffding intervals for regret components.

Assumptions: independent evaluation-world rows; all action values and selected
policy values lie in a user-specified known [lower, upper] interval; selected
policy actions are independent of evaluation-world rows. Uses Bonferroni
simultaneous bounds for the max of action means. These intervals are
conservative but remain valid at exact/near ties (unlike a unique-best delta
method). They are not a substitute for sequential-state/nested-MC calibration.
"""
from __future__ import annotations
import math
import numpy as np


def _hoeffding_mean_interval(x, alpha: float, lower: float, upper: float):
    x = np.asarray(x, dtype=float)
    if x.ndim != 1 or x.size < 2 or not np.isfinite(x).all():
        raise ValueError('values must be a finite one-dimensional sample of size >= 2')
    radius = (upper - lower) * math.sqrt(math.log(2.0 / alpha) / (2.0 * x.size))
    return max(lower, float(x.mean()) - radius), min(upper, float(x.mean()) + radius)


def _max_mean_interval(q, alpha: float, lower: float, upper: float):
    # Simultaneous two-sided intervals for every action mean; union bound.
    action_intervals = [
        _hoeffding_mean_interval(q[:, j], alpha / q.shape[1], lower, upper)
        for j in range(q.shape[1])
    ]
    return max(lo for lo, _ in action_intervals), max(hi for _, hi in action_intervals)


def _difference_interval(left, right):
    return (left[0] - right[1], left[1] - right[0])


def _clip_nonnegative(interval, upper):
    # Population regret components are known to lie in [0, upper-lower].
    return (max(0.0, interval[0]), min(upper, interval[1]))


def regret_component_intervals(q_by_world, selected_actions, *, alpha=0.05,
                                bounds=(0.0, 1.0)):
    """Return simultaneous-conservative marginal CIs for EVPI/Rcomp/Rtotal.

    Each component has at least 1-alpha marginal coverage under the stated
    assumptions. The three intervals are not asserted to have joint 1-alpha
    coverage. ``bounds`` must be known support bounds, not estimated extrema.
    """
    q = np.asarray(q_by_world, dtype=float)
    raw_actions = np.asarray(selected_actions)
    lo, hi = map(float, bounds)
    if (q.ndim != 2 or q.shape[0] < 2 or q.shape[1] < 2 or
            not np.isfinite(q).all() or not np.isfinite([lo, hi]).all() or lo >= hi or
            np.any(q < lo) or np.any(q > hi)):
        raise ValueError('q must be finite [n>=2, actions>=2] and within known bounds')
    if (raw_actions.ndim != 1 or len(raw_actions) != len(q)
            or not np.issubdtype(raw_actions.dtype, np.integer)):
        raise ValueError('one valid integer policy action per independent evaluation world required')
    a = raw_actions.astype(int, copy=False)
    if np.any(a < 0) or np.any(a >= q.shape[1]):
        raise ValueError('one valid integer policy action per independent evaluation world required')
    if not (0.0 < alpha < 1.0):
        raise ValueError('alpha must lie strictly between 0 and 1')

    max_mean = _max_mean_interval(q, alpha / 2.0, lo, hi)
    perfect_value = _hoeffding_mean_interval(np.max(q, axis=1), alpha / 2.0, lo, hi)
    policy_values = q[np.arange(len(a)), a]
    policy_value = _hoeffding_mean_interval(policy_values, alpha / 2.0, lo, hi)
    total_rows = np.max(q, axis=1) - policy_values
    total = _hoeffding_mean_interval(total_rows, alpha, 0.0, hi - lo)

    evpi = _clip_nonnegative(_difference_interval(perfect_value, max_mean), hi - lo)
    rcomp = _clip_nonnegative(_difference_interval(max_mean, policy_value), hi - lo)
    return {
        'confidence_level': 1.0 - alpha,
        'method': 'bonferroni_simultaneous_hoeffding_known_bounds',
        'n_worlds': int(len(q)),
        'n_actions': int(q.shape[1]),
        'known_bounds': [lo, hi],
        'evpi': list(evpi),
        'rcomp': list(rcomp),
        'rtotal': list(total),
        'coverage_scope': 'marginal >= 1-alpha per component; not joint across all three',
    }
