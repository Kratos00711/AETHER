"""Independent high-precision Beta-Bernoulli IDS reference (mpmath).

This is a cross-check, not a replacement for ids_quadrature.py. It evaluates
Beta-weighted integrals directly in x using arbitrary precision tanh-sinh
quadrature. To avoid falsely claiming reliability in unresolved endpoint
regimes, the current certified domain is alpha,beta >= 0.5. Inputs outside
that domain are rejected pending a dedicated endpoint treatment.
"""
from __future__ import annotations

import math
import numpy as np


def beta_bernoulli_ids_high_precision(alpha, beta, *, dps: int = 40):
    """Return (delta, mutual_information, variance_information, pstar).

    Uses arbitrary-precision tanh-sinh integration with mpmath. The current
    supported domain is finite Beta shapes >= 0.5 and 2--5 arms; inputs outside
    this explicitly audited envelope are rejected rather than silently accepted.
    This deliberately conservative domain is a validation boundary, not a
    mathematical limitation of the underlying integrals.
    """
    try:
        import mpmath as mp
    except ImportError as exc:  # pragma: no cover - dependency installation path
        raise ImportError("mpmath is required for the high-precision reference") from exc

    a0 = np.asarray(alpha, dtype=float)
    b0 = np.asarray(beta, dtype=float)
    if a0.ndim != 1 or a0.size < 2 or a0.size > 5 or b0.shape != a0.shape:
        raise ValueError("alpha and beta must be matching vectors for 2--5 arms")
    if not np.all(np.isfinite(a0)) or not np.all(np.isfinite(b0)) or np.any(a0 < 0.5) or np.any(b0 < 0.5):
        raise ValueError(
            "high-precision reference supported domain requires finite Beta shapes >= 0.5"
        )
    if not isinstance(dps, int) or dps < 25 or dps > 100:
        raise ValueError("dps must be an integer in [25, 100]")

    with mp.workdps(dps):
        a = [mp.mpf(str(x)) for x in a0]
        b = [mp.mpf(str(x)) for x in b0]
        k = len(a)
        mu = [a[i] / (a[i] + b[i]) for i in range(k)]
        # Endpoint-focused partitions plus tanh-sinh within each subinterval.
        points = [mp.mpf(0), mp.mpf("0.01"), mp.mpf("0.1"), mp.mpf("0.5"),
                  mp.mpf("0.9"), mp.mpf("0.99"), mp.mpf(1)]

        def density(i, x):
            return x ** (a[i] - 1) * (1 - x) ** (b[i] - 1) / mp.beta(a[i], b[i])

        def cdf(i, x):
            return mp.betainc(a[i], b[i], 0, x, regularized=True)

        def lower_first_moment(i, x):
            return mu[i] * mp.betainc(a[i] + 1, b[i], 0, x, regularized=True)

        def integrate(fn):
            return mp.quad(fn, points, method="tanh-sinh")

        pstar = [mp.mpf(0) for _ in range(k)]
        joint = [[mp.mpf(0) for _ in range(k)] for _ in range(k)]
        for winner in range(k):
            pstar[winner] = integrate(
                lambda x, w=winner: density(w, x) * mp.fprod(
                    cdf(j, x) for j in range(k) if j != w))
            joint[winner][winner] = integrate(
                lambda x, w=winner: x * density(w, x) * mp.fprod(
                    cdf(j, x) for j in range(k) if j != w))
            for action in range(k):
                if action == winner:
                    continue
                joint[winner][action] = integrate(
                    lambda x, w=winner, ac=action: density(w, x)
                    * lower_first_moment(ac, x)
                    * mp.fprod(cdf(j, x) for j in range(k) if j != w and j != ac))

        total = mp.fsum(pstar)
        if abs(total - 1) > mp.mpf(10) ** (-(dps // 3)):
            raise ArithmeticError(f"high-precision winner probabilities fail normalization: {mp.nstr(total, 20)}")
        pstar = [z / total for z in pstar]
        joint = [[z / total for z in row] for row in joint]
        conditional = [[joint[i][j] / pstar[i] for j in range(k)] for i in range(k)]
        delta = [mp.fsum(joint[i][i] for i in range(k)) - mu[j] for j in range(k)]
        info, vinfo = [], []
        for action in range(k):
            vi = mp.fsum(pstar[i] * (conditional[i][action] - mu[action]) ** 2 for i in range(k))
            mi = mp.fsum(
                pstar[i] * (conditional[i][action] * mp.log(conditional[i][action] / mu[action])
                + (1 - conditional[i][action]) * mp.log((1 - conditional[i][action]) / (1 - mu[action])))
                for i in range(k)
                if 0 < conditional[i][action] < 1
            )
            # Boundary-safe x log x convention for any exact 0/1 conditional.
            for i in range(k):
                q = conditional[i][action]
                if q == 0:
                    mi += pstar[i] * mp.log(1 / (1 - mu[action]))
                elif q == 1:
                    mi += pstar[i] * mp.log(1 / mu[action])
            info.append(mi)
            vinfo.append(vi)

        out = tuple(np.asarray([float(z) for z in vec], dtype=float)
                    for vec in (delta, info, vinfo, pstar))
        if not all(np.all(np.isfinite(z)) for z in out):
            raise ArithmeticError("non-finite high-precision reference output")
        return out
