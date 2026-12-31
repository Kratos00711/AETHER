"""Minimal paper-aligned partial-search-tree (PST) value semantics.

This module implements the deterministic-transition, finite-tree core of
Sezener & Dayan (UAI 2020): uncertain leaf state-action values Q*_0 have a
joint Gaussian posterior; a root action's static value recursively takes
maxima after replacing leaf values by posterior means, while its dynamic
value averages the recursively optimal value over joint draws of the leaf
values. It is a reference evaluator, not the paper's complete UCT/VOC policy.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Hashable
import numpy as np

from .gaussian_posterior import GaussianPosterior


@dataclass(frozen=True)
class PSTAction:
    """One deterministic edge; exactly one of child or leaf_key is required."""
    name: Hashable
    reward: float = 0.0
    child: "PSTNode | None" = None
    leaf_key: Hashable | None = None

    def __post_init__(self):
        try:
            hash(self.name)
            if self.leaf_key is not None:
                hash(self.leaf_key)
        except TypeError as exc:
            raise ValueError("action and leaf labels must be hashable") from exc
        if not np.isfinite(float(self.reward)):
            raise ValueError("edge reward must be finite")
        if (self.child is None) == (self.leaf_key is None):
            raise ValueError("exactly one of child or leaf_key must be supplied")


@dataclass(frozen=True)
class PSTNode:
    """A finite deterministic search-tree state with at least one action."""
    actions: tuple[PSTAction, ...]

    def __post_init__(self):
        if not self.actions:
            raise ValueError("PST nodes must have at least one action")
        names = [a.name for a in self.actions]
        if len(set(names)) != len(names):
            raise ValueError("action names must be unique within a node")


def _leaf_keys(node: PSTNode) -> set[Hashable]:
    out: set[Hashable] = set()
    for action in node.actions:
        if action.leaf_key is not None:
            out.add(action.leaf_key)
        else:
            out.update(_leaf_keys(action.child))
    return out


def _action_value(action: PSTAction, leaf_values: dict, gamma: float) -> float:
    if action.leaf_key is not None:
        continuation = float(leaf_values[action.leaf_key])
    else:
        continuation = max(_action_value(a, leaf_values, gamma)
                           for a in action.child.actions)
    return float(action.reward + gamma * continuation)


def _root_action_values(root: PSTNode, leaf_values: dict, gamma: float) -> dict:
    return {a.name: _action_value(a, leaf_values, gamma) for a in root.actions}


class GaussianPartialSearchGraph:
    """Deterministic PST with correlated Gaussian uncertain leaf Q-values.

    Each leaf key denotes one state-action in Gamma_n(s_rho). Repeated leaf
    keys share the same latent Q-value, matching a graph's shared state-action
    semantics; distinct keys may still be correlated through the prior.
    """

    def __init__(self, root: PSTNode, posterior: GaussianPosterior,
                 leaf_order: tuple[Hashable, ...], gamma: float = 1.0):
        if not isinstance(root, PSTNode) or not isinstance(posterior, GaussianPosterior):
            raise TypeError("root and posterior have invalid types")
        if not np.isfinite(gamma) or not 0 <= gamma <= 1:
            raise ValueError("gamma must lie in [0, 1]")
        if len(leaf_order) != posterior.dimension or len(set(leaf_order)) != len(leaf_order):
            raise ValueError("leaf_order must uniquely index every posterior dimension")
        try:
            set(leaf_order)
        except TypeError as exc:
            raise ValueError("leaf keys must be hashable") from exc
        used = _leaf_keys(root)
        if used != set(leaf_order):
            raise ValueError("leaf_order must match exactly the leaf keys used by the PST")
        self.root = root
        self.posterior = posterior
        self.leaf_order = tuple(leaf_order)
        self._index = {key: i for i, key in enumerate(self.leaf_order)}
        self.gamma = float(gamma)

    def static_values(self, posterior: GaussianPosterior | None = None) -> dict:
        """phi_n: recurse through the tree using posterior mean leaf values."""
        post = posterior or self.posterior
        self._check_posterior(post)
        q = dict(zip(self.leaf_order, post.mean.tolist()))
        return _root_action_values(self.root, q, self.gamma)

    def dynamic_values(self, posterior: GaussianPosterior | None = None, *,
                       samples: int = 100_000, seed: int = 0,
                       batch_size: int = 10_000) -> tuple[dict, dict]:
        """psi_n: Monte Carlo estimate E_q[Upsilon_n] under joint leaf posterior.

        Returns (root-action estimates, root-action Monte Carlo standard errors).
        Joint draws preserve posterior correlations. This is a numerical
        estimator, not a closed-form evaluation of the dynamic value.
        """
        post = posterior or self.posterior
        self._check_posterior(post)
        if not isinstance(samples, int) or samples < 2:
            raise ValueError("samples must be an integer >= 2")
        if not isinstance(batch_size, int) or batch_size < 1:
            raise ValueError("batch_size must be a positive integer")
        rng = np.random.default_rng(seed)
        names = [a.name for a in self.root.actions]
        count = 0
        mean = np.zeros(len(names), dtype=float)
        m2 = np.zeros(len(names), dtype=float)
        remaining = samples
        while remaining:
            n = min(batch_size, remaining)
            draws = rng.multivariate_normal(post.mean, post.covariance, size=n,
                                            check_valid="raise")
            for row in draws:
                q = dict(zip(self.leaf_order, row.tolist()))
                vals = _root_action_values(self.root, q, self.gamma)
                x = np.asarray([vals[name] for name in names], dtype=float)
                count += 1
                delta = x - mean
                mean += delta / count
                m2 += delta * (x - mean)
            remaining -= n
        se = np.sqrt((m2 / (count - 1)) / count)
        return dict(zip(names, mean.tolist())), dict(zip(names, se.tolist()))

    def sample_leaf_computation(self, leaf_key: Hashable, noise_variance: float,
                                rng: np.random.Generator) -> tuple[float, GaussianPosterior]:
        """Draw rollout-return observation y=Q*_0(leaf)+Normal(0,r), update belief."""
        if leaf_key not in self._index:
            raise ValueError("unknown leaf state-action")
        if not isinstance(rng, np.random.Generator):
            raise TypeError("rng must be a numpy Generator")
        h = np.zeros(self.posterior.dimension)
        h[self._index[leaf_key]] = 1.0
        y = self.posterior.sample_observation(h, noise_variance, rng)
        return y, self.posterior.observe(h, y, noise_variance)

    def expected_one_computation_static_values(self, leaf_key: Hashable,
                                               noise_variance: float, *,
                                               samples: int = 50_000,
                                               seed: int = 0) -> tuple[dict, dict]:
        """MC estimate E[phi_n after one preselected leaf computation]."""
        if leaf_key not in self._index:
            raise ValueError("unknown leaf state-action")
        if not isinstance(samples, int) or samples < 2:
            raise ValueError("samples must be an integer >= 2")
        rng = np.random.default_rng(seed)
        h = np.zeros(self.posterior.dimension)
        h[self._index[leaf_key]] = 1.0
        pred_mean, pred_var = self.posterior.predictive(h, noise_variance)
        ys = rng.normal(pred_mean, np.sqrt(pred_var), size=samples)
        names = [a.name for a in self.root.actions]
        vals = np.empty((samples, len(names)), dtype=float)
        for i, y in enumerate(ys):
            post = self.posterior.observe(h, float(y), noise_variance)
            current = self.static_values(post)
            vals[i] = [current[name] for name in names]
        return (dict(zip(names, vals.mean(axis=0).tolist())),
                dict(zip(names, (vals.std(axis=0, ddof=1) / np.sqrt(samples)).tolist())))

    def _check_posterior(self, posterior):
        if not isinstance(posterior, GaussianPosterior) or posterior.dimension != len(self.leaf_order):
            raise ValueError("posterior dimension does not match PST leaves")
