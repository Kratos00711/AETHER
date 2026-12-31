"""Canonical finite-horizon UCT for explicitly supplied finite-state MDPs.

This module is deliberately separate from GaussianBanditTree. It implements
UCT over persistent state/action nodes, stochastic transition sampling,
rollout closure and discounted-return backup. It is a generic reference
implementation, not yet a canonical reproduction of Sezener & Dayan's
continuous-observation Gaussian metareasoning experiment.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import math
from typing import Hashable, Iterable, Protocol, TypeVar
import numpy as np

S = TypeVar("S", bound=Hashable)
A = TypeVar("A", bound=Hashable)


class FiniteHorizonMDP(Protocol[S, A]):
    def actions(self, state: S) -> Iterable[A]: ...
    def transitions(self, state: S, action: A) -> Iterable[tuple[float, float, S]]: ...
    def terminal_value(self, state: S) -> float: ...


@dataclass
class _Node:
    actions: tuple[Hashable, ...]
    visits: int = 0
    action_visits: dict[Hashable, int] = field(default_factory=dict)
    action_value_sum: dict[Hashable, float] = field(default_factory=dict)
    children: dict[tuple[Hashable, Hashable], tuple[Hashable, int]] = field(default_factory=dict)


@dataclass
class UCTResult:
    action: Hashable | None
    action_values: dict[Hashable, float]
    action_visits: dict[Hashable, int]
    simulations: int
    expanded_nodes: int
    root_visits: int


def _validated_transitions(mdp, state, action):
    raw = list(mdp.transitions(state, action))
    if not raw:
        raise ValueError("each available action must have at least one transition")
    probs = np.asarray([x[0] for x in raw], dtype=float)
    rewards = np.asarray([x[1] for x in raw], dtype=float)
    if (probs.ndim != 1 or not np.all(np.isfinite(probs)) or np.any(probs < 0)
            or not np.isclose(float(probs.sum()), 1.0, atol=1e-10, rtol=1e-10)):
        raise ValueError("transition probabilities must be finite, nonnegative and sum to one")
    if not np.all(np.isfinite(rewards)):
        raise ValueError("transition rewards must be finite")
    for _, _, nxt in raw:
        hash(nxt)
    return raw


def _sample_transition(mdp, state, action, rng):
    """Sample one transition, allowing continuous outcomes when supplied.

    MDPs may implement ``sample_transition(state, action, rng)`` to draw
    directly from a continuous reward/observation model. Otherwise the
    explicitly enumerated finite transition distribution is used.
    """
    sampler = getattr(mdp, "sample_transition", None)
    if callable(sampler):
        reward, next_state = sampler(state, action, rng)
        reward = float(reward)
        if not np.isfinite(reward):
            raise ValueError("sampled transition reward must be finite")
        hash(next_state)
        return reward, next_state
    outcomes = _validated_transitions(mdp, state, action)
    idx = int(rng.choice(len(outcomes), p=np.asarray([x[0] for x in outcomes], float)))
    _, reward, next_state = outcomes[idx]
    return float(reward), next_state


def _terminal_value(mdp, state):
    value = float(mdp.terminal_value(state))
    if not np.isfinite(value):
        raise ValueError("MDP terminal values must be finite")
    return value


def exact_finite_horizon_value(mdp: FiniteHorizonMDP, state: S, horizon: int,
                               gamma: float = 1.0) -> tuple[float, A | None]:
    """Exact Bellman value/action for finite-outcome MDPs; sampler-only models are unsupported."""
    if isinstance(horizon, bool) or not isinstance(horizon, int) or horizon < 0:
        raise ValueError("horizon must be a nonnegative integer")
    if not np.isfinite(gamma) or not 0 <= gamma <= 1:
        raise ValueError("gamma must lie in [0, 1]")
    memo = {}

    def value(s, h):
        key = (s, h)
        if key in memo:
            return memo[key]
        acts = tuple(mdp.actions(s)) if h > 0 else ()
        if not acts:
            ans = _terminal_value(mdp, s), None
        else:
            candidates = []
            for a in acts:
                q = 0.0
                for p, r, ns in _validated_transitions(mdp, s, a):
                    v, _ = value(ns, h - 1)
                    q += p * (r + gamma * v)
                candidates.append((q, a))
            ans = max(candidates, key=lambda z: z[0])
        if not np.isfinite(ans[0]):
            raise ValueError("MDP terminal values must be finite")
        memo[key] = ans
        return ans

    return value(state, horizon)


def run_uct(mdp: FiniteHorizonMDP, root_state: S, horizon: int, *,
            simulations: int = 1000, exploration: float = math.sqrt(2.0),
            gamma: float = 1.0, seed: int = 0) -> UCTResult:
    """Run UCT with persistent nodes keyed by (state, remaining horizon).

    Each simulation selects actions with UCB1, samples an explicit stochastic
    transition, expands a previously unseen child state, and closes the
    simulation with a uniformly random legal-action rollout. Returns are
    backed up through every visited state/action edge.
    """
    if isinstance(horizon, bool) or not isinstance(horizon, int) or horizon < 0:
        raise ValueError("horizon must be a nonnegative integer")
    if isinstance(simulations, bool) or not isinstance(simulations, int) or simulations < 1:
        raise ValueError("simulations must be a positive integer")
    if isinstance(seed, bool) or not isinstance(seed, (int, np.integer)) or seed < 0:
        raise ValueError("seed must be a non-negative integer")
    if not np.isfinite(exploration) or exploration < 0:
        raise ValueError("exploration must be finite and nonnegative")
    if not np.isfinite(gamma) or not 0 <= gamma <= 1:
        raise ValueError("gamma must lie in [0, 1]")
    hash(root_state)
    rng = np.random.default_rng(seed)
    nodes: dict[tuple[Hashable, int], _Node] = {}

    def get_node(s, h):
        key = (s, h)
        if key not in nodes:
            acts = tuple(mdp.actions(s)) if h > 0 else ()
            for a in acts:
                hash(a)
            nodes[key] = _Node(acts, action_visits={a: 0 for a in acts},
                               action_value_sum={a: 0.0 for a in acts})
        return nodes[key], key

    def rollout(s, h):
        if h <= 0:
            return _terminal_value(mdp, s)
        acts = tuple(mdp.actions(s))
        if not acts:
            return _terminal_value(mdp, s)
        a = acts[int(rng.integers(len(acts)))]
        r, ns = _sample_transition(mdp, s, a, rng)
        return r + gamma * rollout(ns, h - 1)

    for _ in range(simulations):
        state, rem = root_state, horizon
        path = []
        while rem > 0:
            node, node_key = get_node(state, rem)
            if not node.actions:
                ret = _terminal_value(mdp, state)
                break
            # Expand any unvisited action before applying UCB to visited ones.
            unvisited = [a for a in node.actions if node.action_visits[a] == 0]
            if unvisited:
                action = unvisited[int(rng.integers(len(unvisited)))]
            else:
                log_n = math.log(max(1, node.visits))
                action = max(
                    node.actions,
                    key=lambda a: node.action_value_sum[a] / node.action_visits[a]
                    + exploration * math.sqrt(log_n / node.action_visits[a]),
                )
            reward, next_state = _sample_transition(mdp, state, action, rng)
            path.append((node_key, action, reward))
            child_key = (next_state, rem - 1)
            is_new = child_key not in nodes
            if is_new:
                child_node, _ = get_node(next_state, rem - 1)
                tail = rollout(next_state, rem - 1)
                # `ret` is the return from the child onward. The reverse
                # backup below adds this edge reward exactly once.
                ret = tail
                break
            state, rem = next_state, rem - 1
        else:
            ret = _terminal_value(mdp, state)
        # Backup discounted return-to-go through every visited state/action edge.
        G = float(ret)
        for node_key, action, reward in reversed(path):
            G = reward + gamma * G
            node = nodes[node_key]
            node.visits += 1
            node.action_visits[action] += 1
            node.action_value_sum[action] += G
    root, _ = get_node(root_state, horizon)
    q = {a: root.action_value_sum[a] / root.action_visits[a]
         for a in root.actions if root.action_visits[a] > 0}
    visits = dict(root.action_visits)
    best = max(q, key=q.get) if q else None
    return UCTResult(best, q, visits, simulations, len(nodes), root.visits)


class PersistentUCT:
    """Stateful UCT sampler that retains its search tree across simulations.

    Each call to :meth:`sample_return` performs exactly one additional UCT
    simulation and returns that simulation's root return. This is useful when
    UCT is called repeatedly as a rollout-sampling subroutine.

    The tree is keyed by (state, remaining horizon); rollout closure uses a
    uniformly random legal action. Samples are adaptive/non-stationary as the
    tree grows, matching the caveat discussed by Sezener & Dayan (2020).
    """

    def __init__(self, mdp: FiniteHorizonMDP, *,
                 exploration: float = math.sqrt(2.0), gamma: float = 1.0,
                 seed: int = 0):
        if not np.isfinite(exploration) or exploration < 0:
            raise ValueError("exploration must be finite and nonnegative")
        if not np.isfinite(gamma) or not 0 <= gamma <= 1:
            raise ValueError("gamma must be finite and lie in [0, 1]")
        if not isinstance(seed, int) or isinstance(seed, bool):
            raise ValueError("seed must be an integer")
        self.mdp = mdp
        self.exploration = float(exploration)
        self.gamma = float(gamma)
        if seed < 0:
            raise ValueError("seed must be a non-negative integer")
        self.rng = np.random.default_rng(seed)
        self.nodes: dict[tuple[Hashable, int], _Node] = {}
        self.simulations = 0

    def _get_node(self, state, horizon):
        key = (state, horizon)
        if key not in self.nodes:
            acts = tuple(self.mdp.actions(state)) if horizon > 0 else ()
            for action in acts:
                hash(action)
            self.nodes[key] = _Node(
                acts, action_visits={a: 0 for a in acts},
                action_value_sum={a: 0.0 for a in acts})
        return self.nodes[key], key

    def _rollout(self, state, horizon):
        if horizon <= 0:
            return _terminal_value(self.mdp, state)
        actions = tuple(self.mdp.actions(state))
        if not actions:
            return _terminal_value(self.mdp, state)
        action = actions[int(self.rng.integers(len(actions)))]
        reward, next_state = _sample_transition(self.mdp, state, action, self.rng)
        return reward + self.gamma * self._rollout(next_state, horizon - 1)

    def sample_return(self, root_state: S, horizon: int) -> float:
        """Perform one persistent-tree UCT simulation and return its sampled return."""
        if not isinstance(horizon, int) or isinstance(horizon, bool) or horizon < 0:
            raise ValueError("horizon must be a nonnegative integer")
        hash(root_state)
        state, remaining = root_state, horizon
        path = []
        while remaining > 0:
            node, node_key = self._get_node(state, remaining)
            if not node.actions:
                ret = _terminal_value(self.mdp, state)
                break
            unvisited = [a for a in node.actions if node.action_visits[a] == 0]
            if unvisited:
                action = unvisited[int(self.rng.integers(len(unvisited)))]
            else:
                log_n = math.log(max(1, node.visits))
                action = max(
                    node.actions,
                    key=lambda a: node.action_value_sum[a] / node.action_visits[a]
                    + self.exploration * math.sqrt(log_n / node.action_visits[a]))
            reward, next_state = _sample_transition(self.mdp, state, action, self.rng)
            path.append((node_key, action, reward))
            child_key = (next_state, remaining - 1)
            if child_key not in self.nodes:
                self._get_node(next_state, remaining - 1)
                # Store child return only; reverse backup adds this edge once.
                ret = self._rollout(next_state, remaining - 1)
                break
            state, remaining = next_state, remaining - 1
        else:
            ret = _terminal_value(self.mdp, state)
        G = float(ret)
        for node_key, action, reward in reversed(path):
            G = reward + self.gamma * G
            node = self.nodes[node_key]
            node.visits += 1
            node.action_visits[action] += 1
            node.action_value_sum[action] += G
        self.simulations += 1
        if not np.isfinite(G):
            raise ValueError("UCT simulation returned a nonfinite value")
        # Return the complete root-to-terminal sample, not only the terminal
        # value. This matters when the path traverses previously expanded nodes.
        return float(G)

    def run(self, root_state: S, horizon: int, simulations: int) -> UCTResult:
        if not isinstance(simulations, int) or isinstance(simulations, bool) or simulations < 1:
            raise ValueError("simulations must be a positive integer")
        for _ in range(simulations):
            self.sample_return(root_state, horizon)
        root, _ = self._get_node(root_state, horizon)
        values = {a: root.action_value_sum[a] / root.action_visits[a]
                  for a in root.actions if root.action_visits[a] > 0}
        action = max(values, key=values.get) if values else None
        return UCTResult(action, values, dict(root.action_visits), simulations,
                         len(self.nodes), root.visits)

    def root_result(self, root_state: S, horizon: int) -> UCTResult:
        root, _ = self._get_node(root_state, horizon)
        values = {a: root.action_value_sum[a] / root.action_visits[a]
                  for a in root.actions if root.action_visits[a] > 0}
        action = max(values, key=values.get) if values else None
        return UCTResult(action, values, dict(root.action_visits), self.simulations,
                         len(self.nodes), root.visits)
