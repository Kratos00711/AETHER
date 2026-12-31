"""Independent-normal KG closed form from the classical KG literature.

This is a source-anchored reference for the Gaussian KG formula. It is kept
separate from AETHER's production independent Beta-Bernoulli one-step KG
comparator; it does not imply those two posterior models are interchangeable.
"""
from __future__ import annotations
import math
import numpy as np
from scipy.special import ndtr


def gaussian_kg_indices(means, prior_variances, observation_noise_variance):
    mu = np.asarray(means, dtype=float)
    var = np.asarray(prior_variances, dtype=float)
    noise = float(observation_noise_variance)
    if mu.ndim != 1 or mu.size < 2 or var.shape != mu.shape:
        raise ValueError("means and variances must be matching vectors with at least two alternatives")
    if not np.all(np.isfinite(mu)) or not np.all(np.isfinite(var)) or np.any(var <= 0):
        raise ValueError("finite means and positive finite variances required")
    if not math.isfinite(noise) or noise <= 0:
        raise ValueError("observation noise variance must be positive and finite")
    out = []
    for i in range(mu.size):
        other = float(np.max(np.delete(mu, i)))
        posterior_mean_sd = math.sqrt(var[i] ** 2 / (var[i] + noise))
        if posterior_mean_sd == 0:
            out.append(0.0)
            continue
        z = -abs((mu[i] - other) / posterior_mean_sd)
        phi = math.exp(-0.5 * z * z) / math.sqrt(2.0 * math.pi)
        f = z * float(ndtr(z)) + phi
        out.append(posterior_mean_sd * f)
    return np.asarray(out, dtype=float)
