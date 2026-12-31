"""Small, deterministic statistical helpers for development gate reporting."""
from __future__ import annotations
import math
import random
from statistics import mean, stdev
from typing import Sequence


def bootstrap_mean_ci(values: Sequence[float], reps: int = 10000, seed: int = 20261130, alpha: float = 0.05):
    if len(values) < 2:
        raise ValueError("at least two clusters required")
    rng = random.Random(seed)
    n = len(values)
    means = []
    for _ in range(reps):
        sample = [values[rng.randrange(n)] for _ in range(n)]
        means.append(sum(sample) / n)
    means.sort()
    lo_i = max(0, int((alpha / 2) * reps))
    hi_i = min(reps - 1, int((1 - alpha / 2) * reps))
    return mean(values), means[lo_i], means[hi_i], stdev(values) / math.sqrt(n)


def required_n_superiority(mu: float, sd: float, margin: float, alpha: float = 0.0166666667, power: float = 0.80) -> int:
    if mu <= margin:
        return 10**9
    # z_{1-alpha} ~= 2.128 for Bonferroni 3-comparison one-sided alpha.
    z_alpha = 2.128
    z_power = 0.842
    n = ((z_alpha + z_power) * sd / (mu - margin)) ** 2
    return max(2, math.ceil(n))


def required_n_noninferiority(mu: float, sd: float, margin: float, alpha: float = 0.0166666667, power: float = 0.80) -> int:
    # H0: candidate - control <= -margin; positive distance to null is mu+margin.
    distance = mu + margin
    if distance <= 0:
        return 10**9
    z_alpha = 2.128
    z_power = 0.842
    n = ((z_alpha + z_power) * sd / distance) ** 2
    return max(2, math.ceil(n))


def sign_flip_pvalue(values: Sequence[float], reps: int = 10000, seed: int = 7319) -> float:
    rng = random.Random(seed)
    observed = abs(sum(values) / len(values))
    n = len(values)
    count = 0
    for _ in range(reps):
        x = sum(v if rng.random() < 0.5 else -v for v in values) / n
        if abs(x) >= observed:
            count += 1
    return (count + 1) / (reps + 1)
