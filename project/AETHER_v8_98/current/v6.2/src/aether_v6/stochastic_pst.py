"""Stochastic-transition partial search trees and one-step VOC(phi) evaluation.

Implements the static value recursion and Definition 3 VOC for a finite PST
with known stochastic transitions and a correlated Gaussian posterior over
leaf state-action values. It is a restricted computational reference, not a
complete reproduction of the authors' UCT rollout sampler or experiment.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from typing import Hashable
import numpy as np

from .gaussian_posterior import GaussianPosterior


@dataclass(frozen=True)
class PSTOutcome:
    probability: float
    child: "StochasticPSTNode | None" = None
    leaf_key: Hashable | None = None
    reward: float = 0.0

    def __post_init__(self):
        p = float(self.probability)
        r = float(self.reward)
        if not np.isfinite(p) or p <= 0:
            raise ValueError("outcome probability must be finite and positive")
        if not np.isfinite(r):
            raise ValueError("outcome reward must be finite")
        if (self.child is None) == (self.leaf_key is None):
            raise ValueError("exactly one of child or leaf_key must be supplied")
        if self.leaf_key is not None:
            try:
                hash(self.leaf_key)
            except TypeError as exc:
                raise ValueError("leaf_key must be hashable") from exc
        elif not isinstance(self.child, StochasticPSTNode):
            raise ValueError("child outcome must reference a StochasticPSTNode")


@dataclass(frozen=True)
class StochasticPSTAction:
    name: Hashable
    outcomes: tuple[PSTOutcome, ...]

    def __post_init__(self):
        try:
            hash(self.name)
        except TypeError as exc:
            raise ValueError("action name must be hashable") from exc
        if not self.outcomes:
            raise ValueError("an action must have at least one outcome")
        if not np.isclose(sum(x.probability for x in self.outcomes), 1.0,
                          atol=1e-12, rtol=1e-12):
            raise ValueError("outcome probabilities must sum to one")


@dataclass(frozen=True)
class StochasticPSTNode:
    actions: tuple[StochasticPSTAction, ...]

    def __post_init__(self):
        if not self.actions:
            raise ValueError("PST node must have at least one action")
        names = [a.name for a in self.actions]
        if len(set(names)) != len(names):
            raise ValueError("action names must be unique within a node")


def _collect_leaf_keys(node: StochasticPSTNode) -> set[Hashable]:
    keys: set[Hashable] = set()
    for action in node.actions:
        for outcome in action.outcomes:
            if outcome.leaf_key is not None:
                keys.add(outcome.leaf_key)
            else:
                keys.update(_collect_leaf_keys(outcome.child))
    return keys


def build_binary_stochastic_pst(height: int, correct_transition_probability: float = 0.75
                                ) -> tuple[StochasticPSTNode, tuple[tuple[str, str], ...]]:
    """Build a full binary PST; leaves are state-action pairs at `height`.

    LEFT requests child prefix 0 and RIGHT requests prefix 1. The requested
    child is reached with probability p; the other child with probability 1-p.
    Each terminal state at depth `height` has two uncertain action-value leaves.
    """
    if not isinstance(height, int) or isinstance(height, bool) or height < 1:
        raise ValueError("height must be a positive integer")
    p = float(correct_transition_probability)
    if not np.isfinite(p) or not 0.5 <= p <= 1.0:
        raise ValueError("correct_transition_probability must lie in [0.5, 1]")

    @lru_cache(maxsize=None)
    def build(prefix: str) -> StochasticPSTNode:
        if len(prefix) == height:
            return StochasticPSTNode(tuple(
                StochasticPSTAction(action, (PSTOutcome(1.0, leaf_key=(prefix, action)),))
                for action in ("LEFT", "RIGHT")
            ))
        actions = []
        for action, requested in (("LEFT", "0"), ("RIGHT", "1")):
            other = "1" if requested == "0" else "0"
            outcomes = (PSTOutcome(p, child=build(prefix + requested)),)
            if p < 1.0:
                outcomes += (PSTOutcome(1.0 - p, child=build(prefix + other)),)
            actions.append(StochasticPSTAction(action, outcomes))
        return StochasticPSTNode(tuple(actions))

    root = build("")
    leaves = tuple((format(i, f"0{height}b"), action)
                   for i in range(2 ** height) for action in ("LEFT", "RIGHT"))
    return root, leaves


@dataclass(frozen=True)
class VOCEstimate:
    value: float
    standard_error: float
    samples: int


class GaussianStochasticPartialSearchGraph:
    """Static stochastic PST values and Monte Carlo one-step VOC(phi).

    For an internal action, static value is the transition-probability-weighted
    expectation of reward plus the maximum static value at each successor.
    Terminal state-action values are posterior means of Gaussian leaf variables.
    """

    def __init__(self, root: StochasticPSTNode, posterior: GaussianPosterior,
                 leaf_order: tuple[Hashable, ...], gamma: float = 1.0):
        if not isinstance(root, StochasticPSTNode) or not isinstance(posterior, GaussianPosterior):
            raise TypeError("root and posterior have invalid types")
        if not np.isfinite(gamma) or not 0 <= gamma <= 1:
            raise ValueError("gamma must lie in [0,1]")
        if len(leaf_order) != posterior.dimension or len(set(leaf_order)) != len(leaf_order):
            raise ValueError("leaf_order must uniquely index posterior dimensions")
        try:
            set(leaf_order)
        except TypeError as exc:
            raise ValueError("leaf keys must be hashable") from exc
        if _collect_leaf_keys(root) != set(leaf_order):
            raise ValueError("leaf_order must exactly match PST terminal state-actions")
        self.root = root
        self.posterior = posterior
        self.leaf_order = tuple(leaf_order)
        self._index = {key: i for i, key in enumerate(self.leaf_order)}
        self.gamma = float(gamma)

    def static_values(self, posterior: GaussianPosterior | None = None) -> dict:
        post = posterior or self.posterior
        self._check_posterior(post)
        q = dict(zip(self.leaf_order, post.mean.tolist()))
        return self._node_values(self.root, q)

    def _node_values(self, node: StochasticPSTNode, leaf_values: dict) -> dict:
        result = {}
        for action in node.actions:
            total = 0.0
            for outcome in action.outcomes:
                if outcome.leaf_key is not None:
                    continuation = float(leaf_values[outcome.leaf_key])
                else:
                    continuation = max(self._node_values(outcome.child, leaf_values).values())
                total += outcome.probability * (outcome.reward + self.gamma * continuation)
            result[action.name] = float(total)
        return result

    def _node_values_batch(self, node: StochasticPSTNode, leaf_values: np.ndarray) -> dict:
        """Vectorized static backup for rows of posterior-mean vectors."""
        result = {}
        for action in node.actions:
            total = np.zeros(leaf_values.shape[0], dtype=float)
            for outcome in action.outcomes:
                if outcome.leaf_key is not None:
                    continuation = leaf_values[:, self._index[outcome.leaf_key]]
                else:
                    child_values = self._node_values_batch(outcome.child, leaf_values)
                    continuation = np.maximum.reduce(list(child_values.values()))
                total += outcome.probability * (outcome.reward + self.gamma * continuation)
            result[action.name] = total
        return result

    def candidate_voc_phi(self, leaf_key: Hashable, noise_variance: float, *,
                          samples: int = 50_000, seed: int = 0,
                          standard_normals: np.ndarray | None = None) -> VOCEstimate:
        """Estimate Definition 3 VOC(phi) for one leaf computation.

        VOC = E_y[max_a phi_a(posterior_after_y)] - max_a phi_a(current).
        Uses common standard-normal draws when supplied; returns sample SE.
        The static root recursion includes stochastic transition averaging.
        """
        if leaf_key not in self._index:
            raise ValueError("unknown candidate leaf computation")
        if not isinstance(samples, int) or isinstance(samples, bool) or samples < 2:
            raise ValueError("samples must be an integer >= 2")
        r = float(noise_variance)
        if not np.isfinite(r) or r <= 0:
            raise ValueError("noise_variance must be finite and positive")
        h = np.zeros(self.posterior.dimension)
        h[self._index[leaf_key]] = 1.0
        pred_mean, pred_var = self.posterior.predictive(h, r)
        if standard_normals is None:
            z = np.random.default_rng(seed).standard_normal(samples)
        else:
            z = np.asarray(standard_normals, dtype=float)
            if z.shape != (samples,) or not np.all(np.isfinite(z)):
                raise ValueError("standard_normals must be a finite vector of length samples")
        base = max(self.static_values().values())
        # Conditional posterior means are affine in the standardized
        # predictive observation z: mu_y = mu + Cov(q,Q_j)/sqrt(Var(y))*z.
        # Static phi depends on posterior means only, so no per-sample matrix
        # update is needed. This is algebraically the same Gaussian update.
        j = self._index[leaf_key]
        posterior_means = (self.posterior.mean[None, :] +
                           z[:, None] * self.posterior.covariance[:, j][None, :] / np.sqrt(pred_var))
        root_values = self._node_values_batch(self.root, posterior_means)
        best_after = np.maximum.reduce(list(root_values.values()))
        improvements = best_after - base
        # The empirical VOC can be slightly negative from MC error; preserve it.
        return VOCEstimate(float(improvements.mean()),
                           float(improvements.std(ddof=1) / np.sqrt(samples)), samples)

    def all_candidate_voc_phi(self, noise_variance: float, *, samples: int = 50_000,
                              seed: int = 0) -> dict[Hashable, VOCEstimate]:
        """Evaluate every candidate with common random numbers for comparisons."""
        z = np.random.default_rng(seed).standard_normal(samples)
        return {key: self.candidate_voc_phi(key, noise_variance, samples=samples,
                                            standard_normals=z)
                for key in self.leaf_order}

    def select_best_candidate_voc_phi(self, noise_variance: float, *,
                                      samples: int = 50_000, seed: int = 0
                                      ) -> tuple[Hashable, VOCEstimate, dict[Hashable, VOCEstimate]]:
        """Return the maximum estimated VOC(phi) candidate and all estimates.

        Ties are resolved by the declared `leaf_order`; finite-MC negative
        estimates are preserved rather than clipped.
        """
        estimates = self.all_candidate_voc_phi(noise_variance, samples=samples, seed=seed)
        best = max(self.leaf_order, key=lambda key: estimates[key].value)
        return best, estimates[best], estimates

    def _check_posterior(self, post):
        if not isinstance(post, GaussianPosterior) or post.dimension != len(self.leaf_order):
            raise ValueError("posterior dimension does not match PST leaves")
