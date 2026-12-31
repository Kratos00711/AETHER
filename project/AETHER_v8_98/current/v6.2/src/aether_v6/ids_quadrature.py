"""Independent deterministic quadrature reference for Beta-Bernoulli IDS statistics.

For independent continuous Beta posteriors, ties have probability zero. The
probability that arm j is optimal and the joint success moment for action a
are evaluated by one-dimensional integrals. This module intentionally does
not call the Monte Carlo implementation in bandit_baselines.py.
"""
from __future__ import annotations

import math
import warnings
import numpy as np
from scipy.integrate import quad, IntegrationWarning
from scipy.special import beta as beta_fn, betainc


def beta_bernoulli_ids_reference(alpha, beta, *, epsabs=2e-10, epsrel=2e-9, limit=500,
                                 quadrature_order=64, max_order=2048):
    """Return (delta, mutual_information, variance_information, pstar).

    Independent one-dimensional integrals are evaluated on the logit line.
    The substitution x=logistic(t) turns Beta endpoint singularities into
    exponentially decaying tails, including alpha or beta below one. QUADPACK
    warnings and failed error estimates are treated as hard failures.
    """
    from scipy.integrate import quad, IntegrationWarning
    from scipy.special import expit, betaln
    import warnings

    a = np.asarray(alpha, dtype=float)
    b = np.asarray(beta, dtype=float)
    if a.ndim != 1 or a.size == 0 or b.shape != a.shape:
        raise ValueError("alpha and beta must be nonempty matching vectors")
    if not np.all(np.isfinite(a)) or not np.all(np.isfinite(b)) or np.any(a <= 0) or np.any(b <= 0):
        raise ValueError("alpha and beta must be finite and strictly positive")
    if epsabs <= 0 or epsrel <= 0 or limit < 50:
        raise ValueError("invalid quadrature tolerances")

    k = len(a)
    mu = a / (a + b)
    log_beta = betaln(a, b)

    def beta_logit_density(i, t):
        # f_X(x) dx/dt, with x=expit(t).
        log_x = -np.logaddexp(0.0, -t)
        log_one_minus_x = -np.logaddexp(0.0, t)
        return math.exp(a[i] * log_x + b[i] * log_one_minus_x - log_beta[i])

    def cdf(i, x):
        return float(betainc(a[i], b[i], x))

    def lower_moment(i, x):
        return mu[i] * float(betainc(a[i] + 1.0, b[i], x))

    def checked_quad(func):
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always", IntegrationWarning)
            value, error = quad(func, -np.inf, np.inf, epsabs=epsabs, epsrel=epsrel, limit=limit)
        warned = [w for w in caught if issubclass(w.category, IntegrationWarning)]
        if warned:
            raise ArithmeticError(f"logit quadrature did not certify requested tolerance: {warned[0].message}")
        if not np.isfinite(value) or not np.isfinite(error) or error > max(epsabs, epsrel * abs(value)) * 5:
            raise ArithmeticError(f"logit quadrature error estimate too large: value={value}, error={error}")
        return float(value)

    pstar = np.zeros(k)
    joint = np.zeros((k, k))
    for winner in range(k):
        def terms(t):
            x = float(expit(t))
            w = beta_logit_density(winner, t)
            others = np.ones(k)
            for ell in range(k):
                if ell != winner:
                    others[ell] = cdf(ell, x)
            return x, w, others

        pstar[winner] = checked_quad(lambda t: (lambda z: z[1] * np.prod([z[2][ell] for ell in range(k) if ell != winner]))(terms(t)))
        joint[winner, winner] = checked_quad(lambda t: (lambda z: z[0] * z[1] * np.prod([z[2][ell] for ell in range(k) if ell != winner]))(terms(t)))
        for action in range(k):
            if action == winner:
                continue
            def integrand(t, action=action):
                x, density, cdfs = terms(t)
                prod = 1.0
                for ell in range(k):
                    if ell != winner and ell != action:
                        prod *= cdfs[ell]
                return density * lower_moment(action, x) * prod
            joint[winner, action] = checked_quad(integrand)

    total = float(np.sum(pstar))
    if not np.isfinite(total) or abs(total - 1.0) > 2e-7:
        raise ArithmeticError(f"logit quadrature winner probabilities fail normalization: sum={total}")
    pstar /= total
    joint /= total
    conditional = np.divide(joint, pstar[:, None], out=np.zeros_like(joint), where=pstar[:, None] > 0)
    delta = np.trace(joint) - mu
    info = np.zeros(k)
    vinfo = np.sum(pstar[:, None] * (conditional - mu[None, :]) ** 2, axis=0)
    for action in range(k):
        q = np.clip(conditional[:, action], 0.0, 1.0)
        terms_info = np.zeros(k)
        mask = q > 0
        terms_info[mask] += q[mask] * np.log(q[mask] / mu[action])
        mask = q < 1
        terms_info[mask] += (1 - q[mask]) * np.log((1 - q[mask]) / (1 - mu[action]))
        info[action] = float(np.dot(pstar, terms_info))
    tol = max(2e-7, 100 * epsabs)
    if np.min(delta) < -tol or np.min(info) < -tol or np.min(vinfo) < -tol:
        raise ArithmeticError("logit quadrature produced materially negative IDS statistics")
    return delta, info, vinfo, pstar
