"""Persistent UCT rollout sampling for stochastic bandit-tree PST leaves.

A leaf state-action (prefix, LEFT/RIGHT) is evaluated by sampling its first
stochastic transition, then querying a persistent UCT tree rooted at the
successor state. UCT returns one cumulative rollout return per computation.

The returned sequence is adaptive/non-stationary because the UCT trees persist.
The Gaussian posterior update is therefore a modelling assumption, not a claim
that rollout returns are genuinely IID Gaussian. The observation variance is
explicit and must be calibrated/tuned independently.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Hashable
import numpy as np

from .bandit_tree import StochasticBanditTree
from .gaussian_posterior import GaussianPosterior
from .uct_mcts import PersistentUCT


@dataclass(frozen=True)
class RolloutObservation:
    leaf_key: tuple[str, str]
    successor_state: str
    value: float
    tree_simulations: int
    tree_nodes: int


@dataclass(frozen=True)
class RolloutCalibration:
    """Descriptive comparison of rollout returns with optimal Q*.

    `bias` and `naive_iid_z_score` are retained for backward compatibility.
    They are not identified pure Monte Carlo bias or calibrated z statistics:
    the persistent UCT policy evolves and may be suboptimal at finite search.
    Prefer the explicit alias properties in new code.
    """
    leaf_key: tuple[str, str]
    truth: float
    sample_mean: float
    sample_variance: float
    naive_iid_standard_error: float
    bias: float
    naive_iid_z_score: float
    samples: int
    mean_squared_error: float

    @property
    def deviation_from_q_star(self) -> float:
        """Observed sample-mean deviation from optimal Q*, not pure MC bias."""
        return self.bias

    @property
    def naive_iid_z_score_descriptive_only(self) -> float:
        """Backward-compatible IID-form ratio; not calibrated for adaptive returns."""
        return self.naive_iid_z_score


class _BanditTreeMDP:
    """UCT adapter: binary-prefix states, zero internal rewards, noisy arm reward."""

    def __init__(self, env: StochasticBanditTree):
        self.env = env

    def actions(self, state: str):
        return ("LEFT", "RIGHT") if len(state) < self.env.config.depth else ()

    def transitions(self, state: str, action: str):
        if action not in ("LEFT", "RIGHT") or len(state) >= self.env.config.depth:
            raise ValueError("invalid bandit-tree state/action")
        p = self.env.config.correct_transition_probability
        requested = "0" if action == "LEFT" else "1"
        other = "1" if requested == "0" else "0"
        children = [(p, state + requested)]
        if p < 1.0:
            children.append((1.0 - p, state + other))
        result = []
        for probability, child in children:
            reward = (float(self.env.arm_means[int(child, 2)])
                      if len(child) == self.env.config.depth else 0.0)
            result.append((probability, reward, child))
        return tuple(result)

    def sample_transition(self, state: str, action: str, rng: np.random.Generator):
        child = self.env.sample_transition(state, action, rng)
        reward = (self.env.sample_arm_observation(int(child, 2), rng)
                  if len(child) == self.env.config.depth else 0.0)
        return reward, child

    @staticmethod
    def terminal_value(state: str) -> float:
        return 0.0


class UCTLeafRolloutSampler:
    """One persistent UCT search tree per successor state of each PST leaf.

    For candidate (prefix, action), the first transition is sampled according
    to the benchmark dynamics. If it reaches a terminal arm, the noisy arm
    reward is returned directly. Otherwise, one additional simulation is run
    in the persistent UCT tree rooted at that successor state.
    """

    def __init__(self, env: StochasticBanditTree, pst_height: int, *,
                 exploration: float = np.sqrt(2.0), seed: int = 0):
        if not isinstance(env, StochasticBanditTree):
            raise TypeError("env must be StochasticBanditTree")
        if (not isinstance(pst_height, int) or isinstance(pst_height, bool)
                or not 1 <= pst_height < env.config.depth):
            raise ValueError("pst_height must lie in [1, environment depth - 1]")
        if not np.isfinite(exploration) or exploration < 0:
            raise ValueError("exploration must be finite and nonnegative")
        if not isinstance(seed, int) or isinstance(seed, bool):
            raise ValueError("seed must be an integer")
        self.env = env
        self.pst_height = pst_height
        self.exploration = float(exploration)
        self.seed = seed
        self.rng = np.random.default_rng(seed)
        self.mdp = _BanditTreeMDP(env)
        self._trees: dict[tuple[str, int], PersistentUCT] = {}
        self._leaf_samples: dict[tuple[str, str], int] = {}

    @property
    def tree_count(self) -> int:
        return len(self._trees)

    @property
    def total_tree_simulations(self) -> int:
        return int(sum(tree.simulations for tree in self._trees.values()))

    def _tree(self, successor: str, remaining: int) -> PersistentUCT:
        key = (successor, remaining)
        if key not in self._trees:
            # Deterministic, prefix-specific seed; no dependence on Python hash randomization.
            seed = self.seed + int(successor or "0", 2) + 104729 * (remaining + 1)
            self._trees[key] = PersistentUCT(
                self.mdp, exploration=self.exploration, gamma=1.0, seed=seed)
        return self._trees[key]

    def sample(self, leaf_key: tuple[str, str]) -> RolloutObservation:
        if (not isinstance(leaf_key, tuple) or len(leaf_key) != 2
                or not isinstance(leaf_key[0], str)
                or leaf_key[1] not in ("LEFT", "RIGHT")
                or len(leaf_key[0]) != self.pst_height
                or any(bit not in "01" for bit in leaf_key[0])):
            raise ValueError("leaf_key must be (binary prefix at PST height, LEFT/RIGHT)")
        prefix, action = leaf_key
        successor = self.env.sample_transition(prefix, action, self.rng)
        remaining = self.env.config.depth - len(successor)
        if remaining == 0:
            value = self.env.sample_arm_observation(int(successor, 2), self.rng)
            tree_simulations, tree_nodes = 0, 0
        else:
            tree = self._tree(successor, remaining)
            value = tree.sample_return(successor, remaining)
            tree_simulations, tree_nodes = tree.simulations, len(tree.nodes)
        self._leaf_samples[leaf_key] = self._leaf_samples.get(leaf_key, 0) + 1
        return RolloutObservation(leaf_key, successor, float(value),
                                  tree_simulations, tree_nodes)

    def sample_many(self, leaf_key: tuple[str, str], samples: int) -> np.ndarray:
        if not isinstance(samples, int) or isinstance(samples, bool) or samples < 2:
            raise ValueError("samples must be an integer >= 2")
        return np.asarray([self.sample(leaf_key).value for _ in range(samples)], dtype=float)

    def calibrate(self, leaf_key: tuple[str, str], samples: int) -> RolloutCalibration:
        """Describe rollout-return deviation from exact Q* on a development instance.

        The deviation conflates finite-search continuation-policy gap and
        Monte Carlo error; it is not an identified pure sampling bias. The
        IID-form standard error/z score are descriptive only because the
        persistent UCT sequence is adaptive and potentially non-stationary.
        """
        values = self.sample_many(leaf_key, samples)
        truth_map = self.env.leaf_state_action_values(self.pst_height)
        truth = float(truth_map[leaf_key])
        mean = float(values.mean())
        variance = float(values.var(ddof=1))
        # Descriptive IID-form SE only: persistent UCT makes returns adaptive,
        # so this is not a calibrated standard error without dependence analysis.
        naive_iid_se = float(np.sqrt(variance / samples))
        bias = mean - truth
        naive_iid_z = (float(bias / naive_iid_se) if naive_iid_se > 0
                       else (0.0 if bias == 0 else float(np.sign(bias) * np.inf)))
        return RolloutCalibration(leaf_key, truth, mean, variance, naive_iid_se, bias, naive_iid_z,
                                  samples, float(np.mean((values - truth) ** 2)))


def update_gaussian_leaf_posterior(posterior: GaussianPosterior,
                                   leaf_order: tuple[Hashable, ...],
                                   observation: RolloutObservation,
                                   noise_variance: float) -> GaussianPosterior:
    """Apply one explicit Gaussian likelihood update for a UCT rollout return.

    `noise_variance` is an assumed likelihood variance. Because UCT returns are
    adaptive and need not be Gaussian/IID, callers must validate this variance
    against independent rollout calibration before interpreting posterior
    uncertainty as calibrated.
    """
    if not isinstance(posterior, GaussianPosterior):
        raise TypeError("posterior must be GaussianPosterior")
    if len(leaf_order) != posterior.dimension or len(set(leaf_order)) != len(leaf_order):
        raise ValueError("leaf_order must uniquely match posterior dimensions")
    try:
        index = {key: i for i, key in enumerate(leaf_order)}
        j = index[observation.leaf_key]
    except (KeyError, TypeError) as exc:
        raise ValueError("observation leaf key is not present in leaf_order") from exc
    h = np.zeros(posterior.dimension, dtype=float)
    h[j] = 1.0
    return posterior.observe(h, observation.value, noise_variance)
