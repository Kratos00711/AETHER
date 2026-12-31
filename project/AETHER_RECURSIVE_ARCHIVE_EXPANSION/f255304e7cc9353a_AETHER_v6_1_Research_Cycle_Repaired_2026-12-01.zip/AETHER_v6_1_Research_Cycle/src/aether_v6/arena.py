"""Stateful Arena-Deep with persistent Beta-Bernoulli contexts.

A probe is a paid batch diagnostic (default three Bernoulli trials), while a
harvest is one Bernoulli trial that also yields reward. This prevents the
probe action from being trivially dominated by an equally informative,
reward-producing harvest.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from typing import NamedTuple
import math
import random


class Action(NamedTuple):
    kind: str
    context: int


@dataclass(frozen=True)
class StatefulSpec:
    agent_id: str
    horizon: int
    priors: tuple[tuple[float, float], ...]
    stake: float = 1.0
    probe_cost: float = 0.02
    invest_cost: float = 0.10
    uninvested_success_reward: float = 0.20
    invested_success_reward: float = 1.00
    learning_rate: float = 1.0
    probe_batch_size: int = 3

    def __post_init__(self):
        if not self.agent_id or not isinstance(self.horizon, int) or isinstance(self.horizon, bool) or self.horizon < 1:
            raise ValueError("agent_id and positive integer horizon required")
        if len(self.priors) < 2:
            raise ValueError("at least two contexts required")
        if any(len(p) != 2 or any(not math.isfinite(x) or x <= 0 for x in p) for p in self.priors):
            raise ValueError("each Beta prior must have positive finite alpha,beta")
        if not math.isfinite(self.stake) or self.stake <= 0:
            raise ValueError("stake must be positive")
        if any(not math.isfinite(x) or x < 0 for x in (self.probe_cost, self.invest_cost)):
            raise ValueError("costs must be finite and non-negative")
        if not (math.isfinite(self.uninvested_success_reward) and math.isfinite(self.invested_success_reward)):
            raise ValueError("rewards must be finite")
        if not math.isfinite(self.learning_rate) or not (0.0 < self.learning_rate <= 1.0):
            raise ValueError("learning_rate must lie in (0, 1]")
        if not isinstance(self.probe_batch_size, int) or isinstance(self.probe_batch_size, bool) or self.probe_batch_size < 1:
            raise ValueError("probe_batch_size must be a positive integer")


Counts = tuple[float, ...]
State = tuple[Counts, int]


def posterior_mean(spec: StatefulSpec, counts: Counts, i: int) -> float:
    alpha, beta = spec.priors[i]
    successes, failures = counts[2 * i:2 * i + 2]
    return (alpha + successes) / (alpha + beta + successes + failures)


def beta_binomial_probabilities(alpha: float, beta: float, n: int) -> tuple[float, ...]:
    """Predictive probabilities for k successes in n Beta-Bernoulli probes."""
    if alpha <= 0 or beta <= 0 or n < 1:
        raise ValueError("invalid Beta-binomial parameters")
    log_beta_prior = math.lgamma(alpha) + math.lgamma(beta) - math.lgamma(alpha + beta)
    log_weights = []
    for k in range(n + 1):
        log_choose = math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)
        a = alpha + k
        b = beta + n - k
        log_beta_post = math.lgamma(a) + math.lgamma(b) - math.lgamma(a + b)
        log_weights.append(log_choose + log_beta_post - log_beta_prior)
    peak = max(log_weights)
    weights = [math.exp(value - peak) for value in log_weights]
    total = sum(weights)
    return tuple(value / total for value in weights)


def legal_actions(spec: StatefulSpec, invested: int) -> tuple[Action, ...]:
    out = []
    for i in range(len(spec.priors)):
        out.append(Action("probe", i))
        if not (invested & (1 << i)):
            out.append(Action("invest", i))
        out.append(Action("harvest", i))
    return tuple(out)


def transition(spec: StatefulSpec, state: State, action: Action, outcome: int) -> tuple[State, float]:
    counts, mask = state
    i = action.context
    if i not in range(len(spec.priors)):
        raise ValueError("invalid context")
    nxt = list(counts)
    reward = 0.0

    if action.kind == "probe":
        if not isinstance(outcome, int) or isinstance(outcome, bool) or not (0 <= outcome <= spec.probe_batch_size):
            raise ValueError("probe outcome must be a success count within the batch")
        reward = -spec.probe_cost * spec.stake
        nxt[2 * i] += spec.learning_rate * outcome
        nxt[2 * i + 1] += spec.learning_rate * (spec.probe_batch_size - outcome)
    elif action.kind == "invest":
        if mask & (1 << i):
            raise ValueError("context already invested")
        reward = -spec.invest_cost * spec.stake
        mask |= 1 << i
    elif action.kind == "harvest":
        if outcome not in (0, 1):
            raise ValueError("harvest outcome must be binary")
        amount = spec.invested_success_reward if mask & (1 << i) else spec.uninvested_success_reward
        reward = spec.stake * amount * outcome
        nxt[2 * i + (0 if outcome else 1)] += spec.learning_rate
    else:
        raise ValueError("unknown action")

    return (tuple(nxt), mask), reward


def _action_value(spec, counts, mask, remaining, action, continuation):
    i = action.context
    if action.kind == "probe":
        alpha = spec.priors[i][0] + counts[2 * i]
        beta = spec.priors[i][1] + counts[2 * i + 1]
        probabilities = beta_binomial_probabilities(alpha, beta, spec.probe_batch_size)
        value = 0.0
        for successes, probability in enumerate(probabilities):
            next_state, reward = transition(spec, (counts, mask), action, successes)
            value += probability * (reward + continuation(next_state[0], next_state[1], remaining - 1))
        return value

    if action.kind == "harvest":
        probability_success = posterior_mean(spec, counts, i)
        value = 0.0
        for outcome, probability in ((1, probability_success), (0, 1 - probability_success)):
            next_state, reward = transition(spec, (counts, mask), action, outcome)
            value += probability * (reward + continuation(next_state[0], next_state[1], remaining - 1))
        return value

    next_state, reward = transition(spec, (counts, mask), action, 0)
    return reward + continuation(next_state[0], next_state[1], remaining - 1)


class StatefulArena:
    def __init__(self, spec: StatefulSpec, seed: int, theta: tuple[float, ...] | None = None):
        self.spec = spec
        self.rng = random.Random(seed)
        if theta is None:
            self.theta = tuple(self.rng.betavariate(a, b) for a, b in spec.priors)
        else:
            if len(theta) != len(spec.priors) or any(not 0 <= x <= 1 for x in theta):
                raise ValueError("invalid theta")
            self.theta = tuple(theta)
        self.reset()

    def reset(self):
        self.counts = (0.0,) * (2 * len(self.spec.priors))
        self.invested = 0
        self.t = 0
        self.total_reward = 0.0
        self.history = []
        return (self.counts, self.invested)

    def step(self, action: Action):
        if self.t >= self.spec.horizon:
            raise RuntimeError("episode complete")
        if action not in legal_actions(self.spec, self.invested):
            raise ValueError("illegal action")
        i = action.context
        if action.kind == "probe":
            outcome = sum(self.rng.random() < self.theta[i] for _ in range(self.spec.probe_batch_size))
        elif action.kind == "harvest":
            outcome = int(self.rng.random() < self.theta[i])
        else:
            outcome = 0
        state, reward = transition(self.spec, (self.counts, self.invested), action, outcome)
        self.counts, self.invested = state
        self.t += 1
        self.total_reward += reward
        self.history.append((action, outcome, reward))
        return outcome, reward, self.t == self.spec.horizon


class ExactStatefulDP:
    def __init__(self, spec: StatefulSpec):
        if spec.learning_rate != 1.0:
            raise ValueError("exact Bayesian DP requires learning_rate=1; discounted counts are not a static-parameter Bayes posterior")
        self.spec = spec
        self.k = len(spec.priors)
        self._v = lru_cache(None)(self._value)

    def _value(self, counts, mask, remaining):
        if remaining == 0:
            return 0.0
        best = -float("inf")
        for action in legal_actions(self.spec, mask):
            value = _action_value(
                self.spec, counts, mask, remaining, action,
                lambda next_counts, next_mask, next_remaining:
                    self._v(next_counts, next_mask, next_remaining)
            )
            best = max(best, value)
        return best

    def value(self, counts=None, invested=0, remaining=None):
        c = (0.0,) * (2 * self.k) if counts is None else tuple(counts)
        rem = self.spec.horizon if remaining is None else remaining
        return self._v(c, invested, rem)

    def action_values(self, counts, invested, remaining):
        return {
            action: _action_value(
                self.spec, tuple(counts), invested, remaining, action,
                lambda next_counts, next_mask, next_remaining:
                    self._v(next_counts, next_mask, next_remaining)
            )
            for action in legal_actions(self.spec, invested)
        }

    def best_action(self, counts, invested, remaining):
        values = self.action_values(counts, invested, remaining)
        return max(values, key=lambda action: (values[action], action.kind, action.context))

    def solve(self):
        counts = (0.0,) * (2 * self.k)
        values = self.action_values(counts, 0, self.spec.horizon)
        action = max(values, key=lambda a: (values[a], a.kind, a.context))
        return {
            "value": values[action],
            "root_action": action,
            "states": self._v.cache_info().currsize,
        }


def b1_action(spec: StatefulSpec, counts: Counts, invested: int, remaining: int) -> Action:
    # Exact one-step posterior-mean reward; deliberately ignores downstream state value.
    values = {}
    for action in legal_actions(spec, invested):
        if action.kind == "probe":
            values[action] = -spec.probe_cost * spec.stake
        elif action.kind == "invest":
            values[action] = -spec.invest_cost * spec.stake
        else:
            amount = spec.invested_success_reward if invested & (1 << action.context) else spec.uninvested_success_reward
            values[action] = spec.stake * posterior_mean(spec, counts, action.context) * amount
    return max(values, key=lambda action: (values[action], action.kind, action.context))


def depth_d_expectimax_action(spec: StatefulSpec, counts, invested, remaining, depth):
    @lru_cache(None)
    def leaf(c, m, r):
        if r == 0:
            return 0.0
        action = b1_action(spec, c, m, r)
        return _action_value(
            spec, c, m, r, action,
            lambda next_counts, next_mask, next_remaining:
                leaf(next_counts, next_mask, next_remaining)
        )

    @lru_cache(None)
    def value(c, m, r, d):
        if r == 0:
            return 0.0
        if d == 0:
            return leaf(c, m, r)
        best = -float("inf")
        for action in legal_actions(spec, m):
            q = _action_value(
                spec, c, m, r, action,
                lambda next_counts, next_mask, next_remaining:
                    value(next_counts, next_mask, next_remaining, d - 1)
            )
            best = max(best, q)
        return best

    values = {
        action: _action_value(
            spec, tuple(counts), invested, remaining, action,
            lambda next_counts, next_mask, next_remaining:
                value(next_counts, next_mask, next_remaining, max(0, depth - 1))
        )
        for action in legal_actions(spec, invested)
    }
    return max(values, key=lambda action: (values[action], action.kind, action.context))


def derive_agent_seed(root_seed: int, agent_id: str) -> int:
    """Stable independent RNG substream key for an agent within a root cluster."""
    import hashlib
    return int(root_seed) ^ int.from_bytes(hashlib.sha256(agent_id.encode("utf-8")).digest()[:8], "big")
