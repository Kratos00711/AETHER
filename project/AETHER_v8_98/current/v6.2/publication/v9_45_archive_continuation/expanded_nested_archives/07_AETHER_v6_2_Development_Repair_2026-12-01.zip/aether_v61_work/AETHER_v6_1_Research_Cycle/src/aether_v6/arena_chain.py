"""Delayed-commitment Bayesian Arena for testing multi-step information value.

A high-return harvest requires prepare -> invest -> harvest. A paid probe returns
a batch of Bernoulli diagnostic trials, whereas harvest returns one Bernoulli
trial and reward. The information action is therefore not trivially dominated
by harvesting.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
import math

from .arena import Action, posterior_mean, beta_binomial_probabilities


@dataclass(frozen=True)
class ChainSpec:
    agent_id: str
    horizon: int
    priors: tuple[tuple[float, float], ...]
    probe_cost: float = 0.03
    prepare_cost: float = 0.04
    invest_cost: float = 0.10
    base_success_reward: float = 0.20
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
        if any(not math.isfinite(x) or x < 0 for x in (self.probe_cost, self.prepare_cost, self.invest_cost)):
            raise ValueError("action costs must be finite and nonnegative")
        if not (math.isfinite(self.base_success_reward) and math.isfinite(self.invested_success_reward)):
            raise ValueError("rewards must be finite")
        if not math.isfinite(self.learning_rate) or not (0 < self.learning_rate <= 1):
            raise ValueError("learning_rate must lie in (0, 1]")
        if not isinstance(self.probe_batch_size, int) or isinstance(self.probe_batch_size, bool) or self.probe_batch_size < 1:
            raise ValueError("probe_batch_size must be a positive integer")


Counts = tuple[float, ...]
ChainState = tuple[Counts, int, int]  # posterior counts, prepared mask, invested mask


def chain_legal_actions(spec: ChainSpec, prepared: int, invested: int):
    actions = []
    for i in range(len(spec.priors)):
        actions.append(Action("probe", i))
        if not (prepared & (1 << i)):
            actions.append(Action("prepare", i))
        elif not (invested & (1 << i)):
            actions.append(Action("invest", i))
        actions.append(Action("harvest", i))
    return tuple(actions)


def chain_transition(spec: ChainSpec, state: ChainState, action: Action, outcome: int):
    counts, prepared, invested = state
    i = action.context
    if i not in range(len(spec.priors)):
        raise ValueError("invalid context")
    nxt = list(counts)
    reward = 0.0

    if action.kind == "probe":
        if not isinstance(outcome, int) or isinstance(outcome, bool) or not (0 <= outcome <= spec.probe_batch_size):
            raise ValueError("probe outcome must be a success count within the batch")
        reward = -spec.probe_cost
        nxt[2 * i] += spec.learning_rate * outcome
        nxt[2 * i + 1] += spec.learning_rate * (spec.probe_batch_size - outcome)
    elif action.kind == "prepare":
        if prepared & (1 << i):
            raise ValueError("context already prepared")
        prepared |= 1 << i
        reward = -spec.prepare_cost
    elif action.kind == "invest":
        if not (prepared & (1 << i)) or invested & (1 << i):
            raise ValueError("investment requires prepared, not-yet-invested context")
        invested |= 1 << i
        reward = -spec.invest_cost
    elif action.kind == "harvest":
        if outcome not in (0, 1):
            raise ValueError("harvest outcome must be binary")
        amount = spec.invested_success_reward if invested & (1 << i) else spec.base_success_reward
        reward = amount * outcome
        nxt[2 * i + (0 if outcome else 1)] += spec.learning_rate
    else:
        raise ValueError("unknown action")
    return (tuple(nxt), prepared, invested), reward


def _chain_action_value(spec, state, remaining, action, continuation):
    counts, prepared, invested = state
    i = action.context
    if action.kind == "probe":
        alpha = spec.priors[i][0] + counts[2 * i]
        beta = spec.priors[i][1] + counts[2 * i + 1]
        probabilities = beta_binomial_probabilities(alpha, beta, spec.probe_batch_size)
        value = 0.0
        for successes, probability in enumerate(probabilities):
            nxt, reward = chain_transition(spec, state, action, successes)
            value += probability * (reward + continuation(nxt, remaining - 1))
        return value
    if action.kind == "harvest":
        p = posterior_mean(spec, counts, i)
        value = 0.0
        for outcome, probability in ((1, p), (0, 1 - p)):
            nxt, reward = chain_transition(spec, state, action, outcome)
            value += probability * (reward + continuation(nxt, remaining - 1))
        return value
    nxt, reward = chain_transition(spec, state, action, 0)
    return reward + continuation(nxt, remaining - 1)


def chain_b1_action(spec: ChainSpec, state: ChainState):
    counts, prepared, invested = state
    values = {}
    for action in chain_legal_actions(spec, prepared, invested):
        if action.kind == "probe":
            values[action] = -spec.probe_cost
        elif action.kind == "prepare":
            values[action] = -spec.prepare_cost
        elif action.kind == "invest":
            values[action] = -spec.invest_cost
        else:
            amount = spec.invested_success_reward if invested & (1 << action.context) else spec.base_success_reward
            values[action] = posterior_mean(spec, counts, action.context) * amount
    return max(values, key=lambda action: (values[action], action.kind, action.context))


def chain_depth_d_action(spec: ChainSpec, state: ChainState, remaining: int, depth: int):
    @lru_cache(None)
    def leaf(counts, prepared, invested, rem):
        if rem <= 0:
            return 0.0
        state_ = (counts, prepared, invested)
        action = chain_b1_action(spec, state_)
        return _chain_action_value(
            spec, state_, rem, action,
            lambda next_state, next_rem: leaf(*next_state, next_rem)
        )

    @lru_cache(None)
    def value(counts, prepared, invested, rem, d):
        if rem <= 0:
            return 0.0
        if d <= 0:
            return leaf(counts, prepared, invested, rem)
        state_ = (counts, prepared, invested)
        best = -float("inf")
        for action in chain_legal_actions(spec, prepared, invested):
            q = _chain_action_value(
                spec, state_, rem, action,
                lambda next_state, next_rem: value(*next_state, next_rem, d - 1)
            )
            best = max(best, q)
        return best

    best_action = None
    best_value = -float("inf")
    for action in chain_legal_actions(spec, state[1], state[2]):
        q = _chain_action_value(
            spec, state, remaining, action,
            lambda next_state, next_rem: value(*next_state, next_rem, max(0, depth - 1))
        )
        if q > best_value:
            best_action, best_value = action, q
    return best_action


class ExactChainDP:
    def __init__(self, spec: ChainSpec):
        if spec.learning_rate != 1.0:
            raise ValueError("exact Bayesian DP requires learning_rate=1; discounted counts are not a static-parameter Bayes posterior")
        self.spec = spec
        self.k = len(spec.priors)
        self._value = lru_cache(None)(self._value_impl)

    def _value_impl(self, counts, prepared, invested, remaining):
        if remaining <= 0:
            return 0.0
        state = (counts, prepared, invested)
        best = -float("inf")
        for action in chain_legal_actions(self.spec, prepared, invested):
            value = _chain_action_value(
                self.spec, state, remaining, action,
                lambda next_state, next_rem: self._value(*next_state, next_rem)
            )
            best = max(best, value)
        return best

    def best_action(self, state, remaining):
        values = {
            action: _chain_action_value(
                self.spec, state, remaining, action,
                lambda next_state, next_rem: self._value(*next_state, next_rem)
            )
            for action in chain_legal_actions(self.spec, state[1], state[2])
        }
        return max(values, key=values.get)

    def solve(self):
        state = ((0.0,) * (2 * self.k), 0, 0)
        action = self.best_action(state, self.spec.horizon)
        return {
            "value": self._value(*state, self.spec.horizon),
            "root_action": action,
            "states": self._value.cache_info().currsize,
        }
