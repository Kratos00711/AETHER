"""Deterministic quadrature reference for the Gaussian-tree VOC special case.

Audit-only implementation. It is intentionally independent of the nested-MC
estimator in :mod:`aether_v6.voc`. Assumptions: independent Gaussian leaf
posteriors, Gaussian observation noise, and a deterministic partition of leaves
into root groups. It is not a general MCTS/search-graph VOC implementation.
"""
from __future__ import annotations

import math
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import ndtr


def expected_max_independent_normals(means, variances, *, epsabs=2e-10, epsrel=2e-10):
    """Compute E[max(X_i)] by one-dimensional CDF integration."""
    mu = np.asarray(means, dtype=float)
    var = np.asarray(variances, dtype=float)
    if mu.ndim != 1 or mu.size == 0 or var.shape != mu.shape:
        raise ValueError("means and variances must be nonempty matching vectors")
    if not np.all(np.isfinite(mu)) or not np.all(np.isfinite(var)) or np.any(var <= 0):
        raise ValueError("finite means and strictly positive finite variances required")
    if mu.size == 1:
        return float(mu[0])
    sd = np.sqrt(var)
    pivot = float(np.max(mu))

    def cdf_product(x):
        return float(np.prod(ndtr((x - mu) / sd)))

    lower, lower_err = quad(cdf_product, -np.inf, pivot, epsabs=epsabs, epsrel=epsrel, limit=250)
    upper, upper_err = quad(lambda x: 1.0 - cdf_product(x), pivot, np.inf,
                            epsabs=epsabs, epsrel=epsrel, limit=250)
    result = pivot - lower + upper
    if not math.isfinite(result) or lower_err + upper_err > max(1e-7, 50 * (epsabs + epsrel * abs(result))):
        raise ArithmeticError("normal-maximum quadrature did not meet its error check")
    return float(result)


def voc_quadrature_reference(groups, means, variances, noise_variance, leaf, *, kind="dynamic", outer_order=80):
    """Deterministic adaptive-quadrature VOC reference for the Gaussian tree.

    ``outer_order`` is retained as an API compatibility parameter and controls
    the requested integration tolerance weakly; the outer integral is adaptive
    and is split at the max-operation kink. The dynamic inner value is evaluated
    by an independent CDF integral, not Monte Carlo.
    """
    groups = tuple(tuple(int(i) for i in g) for g in groups)
    mu = np.asarray(means, dtype=float)
    var = np.asarray(variances, dtype=float)
    noise = float(noise_variance)
    if kind not in ("static", "dynamic"):
        raise ValueError("kind must be 'static' or 'dynamic'")
    if mu.ndim != 1 or var.shape != mu.shape or not np.all(np.isfinite(mu)):
        raise ValueError("finite matching one-dimensional means and variances required")
    if not np.all(np.isfinite(var)) or np.any(var <= 0) or not math.isfinite(noise) or noise <= 0:
        raise ValueError("strictly positive finite prior and noise variances required")
    flat = [i for g in groups for i in g]
    if sorted(flat) != list(range(mu.size)) or not groups or any(not g for g in groups):
        raise ValueError("groups must be a nonempty partition of all leaves")
    if not isinstance(leaf, (int, np.integer)) or not 0 <= int(leaf) < mu.size:
        raise IndexError("leaf index out of range")
    if not isinstance(outer_order, (int, np.integer)) or outer_order < 16:
        raise ValueError("outer_order must be an integer >= 16")

    gi = next(j for j, g in enumerate(groups) if int(leaf) in g)
    group = np.asarray(groups[gi], dtype=int)
    local = int(np.flatnonzero(group == int(leaf))[0])
    post_var = float(var[leaf] * noise / (var[leaf] + noise))
    post_mean_sd = math.sqrt(max(0.0, float(var[leaf]) - post_var))

    if kind == "static":
        root_before = np.asarray([np.max(mu[list(g)]) for g in groups], dtype=float)
    else:
        root_before = np.asarray([
            expected_max_independent_normals(mu[list(g)], var[list(g)]) for g in groups
        ])
    baseline = float(np.max(root_before))
    other = float(np.max(np.delete(root_before, gi))) if len(groups) > 1 else -np.inf

    if post_mean_sd == 0.0:
        return 0.0

    def changed_group_value(z):
        candidate_mean = float(mu[leaf] + post_mean_sd * z)
        changed_mu = mu[group].copy()
        changed_var = var[group].copy()
        changed_mu[local] = candidate_mean
        changed_var[local] = post_var
        if kind == "static":
            return float(np.max(changed_mu))
        return expected_max_independent_normals(changed_mu, changed_var)

    def integrand(z):
        value = max(changed_group_value(z), other)
        return value * math.exp(-0.5 * z * z) / math.sqrt(2.0 * math.pi)

    # max() introduces a kink. Locate and split at the unique crossing because
    # the expected maximum is monotone in the changed leaf's posterior mean.
    split = None
    if math.isfinite(other):
        lo, hi = -16.0, 16.0
        flo, fhi = changed_group_value(lo) - other, changed_group_value(hi) - other
        if flo < 0.0 < fhi:
            split = float(brentq(lambda z: changed_group_value(z) - other, lo, hi,
                                 xtol=2e-12, rtol=2e-12))
    epsabs = max(2e-11, 2e-9 / math.sqrt(float(outer_order) / 80.0))
    epsrel = max(2e-11, 2e-9 / math.sqrt(float(outer_order) / 80.0))
    if split is None:
        expected_after, err = quad(integrand, -np.inf, np.inf,
                                   epsabs=epsabs, epsrel=epsrel, limit=300)
    else:
        left, err_l = quad(integrand, -np.inf, split,
                           epsabs=epsabs / 2, epsrel=epsrel, limit=300)
        right, err_r = quad(integrand, split, np.inf,
                            epsabs=epsabs / 2, epsrel=epsrel, limit=300)
        expected_after, err = left + right, err_l + err_r
    if not math.isfinite(expected_after) or err > max(1e-7, 50 * epsabs):
        raise ArithmeticError("outer VOC quadrature did not meet its error check")
    return float(expected_after - baseline)
