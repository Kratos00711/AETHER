"""Row-wise Bayesian online changepoint detection for categorical responses.

Each context row has an independent run-length posterior and a Dirichlet-
multinomial observation model. This is a bounded BOCPD implementation for
P7 development experiments; it is not a general-purpose streaming library.
"""
from __future__ import annotations

from dataclasses import dataclass
import numpy as np
import numpy.typing as npt

FloatArray = npt.NDArray[np.float64]


@dataclass
class CategoricalBOCPD:
    n_contexts: int = 6
    n_categories: int = 5
    prior: tuple[float, ...] = (1.0, 1.0, 1.0, 1.0, 1.0)
    hazard: float = 1.0 / 40.0
    max_run_length: int = 256

    def __post_init__(self) -> None:
        if (isinstance(self.n_contexts, bool) or not isinstance(self.n_contexts, int)
                or self.n_contexts < 1):
            raise ValueError("n_contexts must be a positive integer")
        if (isinstance(self.n_categories, bool) or not isinstance(self.n_categories, int)
                or self.n_categories < 2):
            raise ValueError("n_categories must be an integer >= 2")
        p = np.asarray(self.prior, dtype=float)
        if p.shape != (self.n_categories,) or np.any(~np.isfinite(p)) or np.any(p <= 0):
            raise ValueError("prior must contain one positive finite value per category")
        if not np.isfinite(self.hazard) or not 0 < self.hazard < 1:
            raise ValueError("hazard must be in (0, 1)")
        if (isinstance(self.max_run_length, bool) or not isinstance(self.max_run_length, int)
                or self.max_run_length < 2):
            raise ValueError("max_run_length must be an integer >= 2")
        self._prior = p
        self.run_probabilities = np.zeros((self.n_contexts, self.max_run_length + 1))
        self.run_probabilities[:, 0] = 1.0
        self.counts = np.zeros((self.n_contexts, self.max_run_length + 1,
                                self.n_categories), dtype=float)
        self.last_changepoint_probability = np.zeros(self.n_contexts, dtype=float)
        self.observations = np.zeros(self.n_contexts, dtype=np.int64)

    def predictive(self, context: int) -> FloatArray:
        self._validate_context(context)
        probs = self.run_probabilities[context]
        alpha = self._prior[None, :] + self.counts[context]
        row_predictives = alpha / alpha.sum(axis=1, keepdims=True)
        out = probs @ row_predictives
        out = np.maximum(out, 0.0)
        return out / out.sum()

    def update(self, context: int, category: int) -> float:
        self._validate_context(context)
        if (isinstance(category, bool) or not isinstance(category, (int, np.integer))
                or category not in range(self.n_categories)):
            raise ValueError("category index out of range")
        old_p = self.run_probabilities[context]
        old_counts = self.counts[context]
        alpha = self._prior[None, :] + old_counts
        predictive = alpha[:, category] / alpha.sum(axis=1)
        joint = old_p * predictive
        # A new run starts from the Dirichlet prior, so its likelihood is the
        # prior-predictive probability, not the run-length-specific likelihood.
        prior_predictive = float(self._prior[category] / self._prior.sum())
        cp_mass = self.hazard * float(old_p.sum()) * prior_predictive
        growth = (1.0 - self.hazard) * joint

        new_p = np.zeros_like(old_p)
        new_counts = np.zeros_like(old_counts)
        new_p[0] = cp_mass
        new_counts[0, category] = 1.0
        new_p[1:] = growth[:-1]
        new_counts[1:] = old_counts[:-1]
        new_counts[1:, category] += 1.0
        normalizer = float(new_p.sum())
        if not np.isfinite(normalizer) or normalizer <= 0:
            raise FloatingPointError("BOCPD run-length posterior lost normalization")
        new_p /= normalizer
        self.run_probabilities[context] = new_p
        self.counts[context] = new_counts
        self.last_changepoint_probability[context] = float(new_p[0])
        self.observations[context] += 1
        return float(new_p[0])

    def reset_context(self, context: int) -> None:
        self._validate_context(context)
        self.run_probabilities[context] = 0.0
        self.run_probabilities[context, 0] = 1.0
        self.counts[context] = 0.0
        self.last_changepoint_probability[context] = 0.0
        self.observations[context] = 0

    def mean(self) -> FloatArray:
        return np.stack([self.predictive(i) for i in range(self.n_contexts)])

    def _validate_context(self, context: int) -> None:
        if (isinstance(context, bool) or not isinstance(context, (int, np.integer))
                or context not in range(self.n_contexts)):
            raise ValueError("context index out of range")
