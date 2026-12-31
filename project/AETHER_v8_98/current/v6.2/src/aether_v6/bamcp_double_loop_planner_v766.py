"""Development BAMCP planner adapter for the source Double-loop domain.

Implements the structure of Guez et al. (2013) Algorithm 1: root posterior
sampling, lazy per-row transition sampling, history-indexed UCT, and a
model-free epsilon-greedy Q-learning rollout policy. This is an independent
Python development implementation, not the authors' C++ code.

The rollout Q-learning rate is an explicit required configuration because
Appendix B reports epsilon=0.5 and c=3 but does not specify every learning-rate
engineering detail in the inspected source. The bounded max_depth used in
unit tests/development runs is also not the paper's measured planning-time
sweep. See docs/AETHER_v7_64_to_v7_68_BAMCP_Double_Loop_Integration.md.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import math
import random
from typing import Optional

from .bamcp_double_loop_v764 import (
    ACTION_COUNT, DISCOUNT, LazyRootSampledModel, STATE_COUNT,
    initial_transition_counts, transition_reward, validate_transition_counts,
)


@dataclass
class _ActionStat:
    visits: int = 0
    value: float = 0.0


@dataclass
class _NodeStat:
    actions: list[_ActionStat] = field(default_factory=lambda: [_ActionStat() for _ in range(ACTION_COUNT)])
    visits: int = 0


class DoubleLoopBAMCPPlanner:
    """Root-sampled UCT planner with an online Q-learning rollout policy."""
    def __init__(self, *, rollout_learning_rate: float, gamma: float = DISCOUNT,
                 rollout_epsilon: float = 0.5, exploration_constant: float = 3.0,
                 reward_cutoff_epsilon: float = 1e-4):
        if not math.isfinite(rollout_learning_rate) or not 0 < rollout_learning_rate <= 1:
            raise ValueError("rollout_learning_rate must be in (0, 1]")
        if not math.isfinite(gamma) or not 0 <= gamma < 1:
            raise ValueError("gamma must be in [0, 1)")
        if not math.isfinite(rollout_epsilon) or not 0 <= rollout_epsilon <= 1:
            raise ValueError("rollout_epsilon must be in [0, 1]")
        if not math.isfinite(exploration_constant) or exploration_constant < 0:
            raise ValueError("exploration_constant must be nonnegative")
        if not math.isfinite(reward_cutoff_epsilon) or reward_cutoff_epsilon <= 0:
            raise ValueError("reward_cutoff_epsilon must be positive")
        self.rollout_learning_rate = float(rollout_learning_rate)
        self.gamma = float(gamma)
        self.rollout_epsilon = float(rollout_epsilon)
        self.exploration_constant = float(exploration_constant)
        self.reward_cutoff_epsilon = float(reward_cutoff_epsilon)
        self.transition_counts = initial_transition_counts()
        self.rollout_q = [[0.0] * ACTION_COUNT for _ in range(STATE_COUNT)]
        self.real_steps = 0

    def observe_real_transition(self, state: int, action: int, next_state: int, reward: Optional[float] = None) -> None:
        """Update posterior counts and rollout Q only from real observations."""
        if isinstance(state, bool) or not isinstance(state, int) or not 0 <= state < STATE_COUNT:
            raise ValueError("invalid state")
        if isinstance(action, bool) or not isinstance(action, int) or action not in (0, 1):
            raise ValueError("invalid action")
        if isinstance(next_state, bool) or not isinstance(next_state, int) or not 0 <= next_state < STATE_COUNT:
            raise ValueError("invalid next_state")
        expected_reward = transition_reward(state, action, next_state)
        observed_reward = expected_reward if reward is None else float(reward)
        if not math.isfinite(observed_reward) or not math.isclose(observed_reward, expected_reward, abs_tol=1e-12):
            raise ValueError("observed reward does not match the declared transition reward function")
        mutable = [[list(row) for row in state_rows] for state_rows in self.transition_counts]
        mutable[state][action][next_state] += 1
        self.transition_counts = tuple(tuple(tuple(row) for row in state_rows) for state_rows in mutable)
        target = observed_reward + self.gamma * max(self.rollout_q[next_state])
        old = self.rollout_q[state][action]
        self.rollout_q[state][action] = old + self.rollout_learning_rate * (target - old)
        self.real_steps += 1

    def _rollout_action(self, state: int, rng: random.Random) -> int:
        if rng.random() < self.rollout_epsilon:
            return rng.randrange(ACTION_COUNT)
        q = self.rollout_q[state]
        best = max(q)
        ties = [a for a, value in enumerate(q) if value == best]
        return ties[rng.randrange(len(ties))]

    def plan(self, state: int, *, simulations: int, seed: int, max_depth: int = 64) -> tuple[int, dict]:
        if isinstance(state, bool) or not isinstance(state, int) or not 0 <= state < STATE_COUNT:
            raise ValueError("state must be an integer in [0, 8]")
        if isinstance(simulations, bool) or not isinstance(simulations, int) or simulations < 1:
            raise ValueError("simulations must be a positive integer")
        if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
            raise ValueError("seed must be a nonnegative integer")
        if isinstance(max_depth, bool) or not isinstance(max_depth, int) or max_depth < 1:
            raise ValueError("max_depth must be a positive integer")

        root_history = (state,)
        tree: dict[tuple[int, ...], _NodeStat] = {}
        seed_rng = random.Random(seed)
        max_observed_depth = 0
        sampled_rows_total = 0
        cutoff_depth = 0
        max_reward = 2.0
        while (self.gamma ** cutoff_depth) * max_reward >= self.reward_cutoff_epsilon and cutoff_depth < max_depth:
            cutoff_depth += 1
        depth_limit = min(max_depth, max(1, cutoff_depth))

        def rollout(current: int, depth: int, model: LazyRootSampledModel, rng: random.Random) -> float:
            nonlocal max_observed_depth
            total = 0.0
            discount = 1.0
            d = depth
            s = current
            while d < depth_limit and (self.gamma ** d) * max_reward >= self.reward_cutoff_epsilon:
                a = self._rollout_action(s, rng)
                nxt = model.sample_next_state(s, a)
                r = transition_reward(s, a, nxt)
                total += discount * r
                discount *= self.gamma
                s = nxt
                d += 1
                max_observed_depth = max(max_observed_depth, d)
            return total

        def simulate(current: int, history: tuple[int, ...], depth: int,
                     model: LazyRootSampledModel, rng: random.Random) -> float:
            nonlocal max_observed_depth
            if depth >= depth_limit or (self.gamma ** depth) * max_reward < self.reward_cutoff_epsilon:
                return 0.0
            node = tree.get(history)
            if node is None:
                node = _NodeStat()
                tree[history] = node
                action = self._rollout_action(current, rng)
                nxt = model.sample_next_state(current, action)
                reward = transition_reward(current, action, nxt)
                value = reward + self.gamma * rollout(nxt, depth + 1, model, rng)
                node.visits = 1
                node.actions[action].visits = 1
                node.actions[action].value = value
                max_observed_depth = max(max_observed_depth, depth + 1)
                return value

            unvisited = [a for a, stat in enumerate(node.actions) if stat.visits == 0]
            if unvisited:
                action = unvisited[0]
            else:
                log_n = math.log(max(1, node.visits))
                action = max(
                    range(ACTION_COUNT),
                    key=lambda a: node.actions[a].value
                    + self.exploration_constant * math.sqrt(log_n / node.actions[a].visits),
                )
            nxt = model.sample_next_state(current, action)
            reward = transition_reward(current, action, nxt)
            child_history = history + (action, nxt)
            value = reward + self.gamma * simulate(nxt, child_history, depth + 1, model, rng)
            stat = node.actions[action]
            stat.visits += 1
            stat.value += (value - stat.value) / stat.visits
            node.visits += 1
            max_observed_depth = max(max_observed_depth, depth + 1)
            return value

        for _ in range(simulations):
            sim_seed = seed_rng.getrandbits(64)
            sim_rng = random.Random(sim_seed ^ 0x9E3779B97F4A7C15)
            model = LazyRootSampledModel(self.transition_counts, seed=sim_seed)
            simulate(state, root_history, 0, model, sim_rng)
            sampled_rows_total += model.sampled_rows

        root = tree[root_history]
        action = max(
            range(ACTION_COUNT),
            key=lambda a: (root.actions[a].value if root.actions[a].visits else -math.inf, -a),
        )
        diagnostics = {
            "simulations": simulations,
            "root_visits": root.visits,
            "root_action_visits": [x.visits for x in root.actions],
            "root_action_mean_returns": [x.value if x.visits else None for x in root.actions],
            "expanded_history_nodes": len(tree),
            "max_observed_depth": max_observed_depth,
            "depth_limit": depth_limit,
            "lazy_transition_rows_sampled_total": sampled_rows_total,
            "mean_lazy_rows_per_simulation": sampled_rows_total / simulations,
            "real_observations_in_posterior": self.real_steps,
            "rollout_learning_rate_aether_setting": self.rollout_learning_rate,
            "rollout_epsilon": self.rollout_epsilon,
            "uct_exploration_constant": self.exploration_constant,
        }
        return action, diagnostics
