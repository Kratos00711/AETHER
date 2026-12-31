"""Independent Bellman oracle for the Bernoulli metalevel probability model.

This module encodes the model specified in Callaway et al. (UAI 2018), Sec.
4.2: independent Beta(1,1) priors (or integer Beta posterior shapes), a paid
computation samples one Bernoulli outcome and updates one arm, terminal reward
is the best posterior mean, and the final metalevel action is STOP.

It is an exact small-instance reference for the object-level metalevel MDP,
not an implementation of BMPS's learned feature-linear policy search.
"""
from __future__ import annotations
from functools import lru_cache


def paper_bernoulli_metalevel_reference(alpha, beta, cost: float, computations: int):
    if len(alpha) == 0 or len(alpha) != len(beta):
        raise ValueError("alpha and beta must be nonempty matching vectors")
    if any(isinstance(x, bool) or int(x) != x or int(x) < 1 for x in (*alpha, *beta)):
        raise ValueError("positive integer Beta shapes required")
    if cost < 0 or not float(cost) < float("inf"):
        raise ValueError("cost must be finite and nonnegative")
    if isinstance(computations, bool) or int(computations) != computations or computations < 0:
        raise ValueError("computations must be a nonnegative integer")
    a0, b0 = tuple(map(int, alpha)), tuple(map(int, beta))

    @lru_cache(None)
    def v(a, b, remaining):
        stop = max(x / (x + y) for x, y in zip(a, b))
        if remaining == 0:
            return stop
        best = stop
        for i in range(len(a)):
            p = a[i] / (a[i] + b[i])
            aa = list(a); aa[i] += 1
            bb = list(b); bb[i] += 1
            q = -float(cost) + p * v(tuple(aa), b, remaining - 1) + (1-p) * v(a, tuple(bb), remaining - 1)
            best = max(best, q)
        return best

    return {"value": float(v(a0, b0, int(computations))),
            "states": v.cache_info().currsize,
            "computations": int(computations),
            "terminal_action": "STOP"}
