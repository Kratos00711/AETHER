"""Track B Arena-Deep: a multi-agent finite-horizon Bayesian response game.

This module is intentionally TrackB-local. Each agent has independent contextual
categorical opponent responses with a Dirichlet prior. Actions select a context;
the observed response updates only that context. Agent-specific payoff scales,
prior concentrations, and horizons create declared heterogeneity.

The exact dynamic program is a Bayes-adaptive oracle for this finite testbed.
It is not a claim about arbitrary partially observable environments.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from typing import Iterable, Sequence
import math
import random
import time

Counts = tuple[int, ...]


@dataclass(frozen=True)
class AgentSpec:
    agent_id: str
    horizon: int
    prior: tuple[float, ...]
    payoff: tuple[tuple[float, ...], ...]
    stake: float = 1.0

    def __post_init__(self) -> None:
        k = len(self.prior)
        if not self.agent_id:
            raise ValueError("agent_id must be non-empty")
        if isinstance(self.horizon, bool) or not isinstance(self.horizon, int) or self.horizon < 0:
            raise ValueError("horizon must be a non-negative integer")
        if k < 2 or any(not math.isfinite(x) or x <= 0 for x in self.prior):
            raise ValueError("prior must contain at least two positive finite concentrations")
        if len(self.payoff) != k or any(len(row) != k for row in self.payoff):
            raise ValueError("payoff must be a square KxK matrix matching prior")
        if any(not math.isfinite(x) for row in self.payoff for x in row):
            raise ValueError("payoffs must be finite")
        if not math.isfinite(self.stake) or self.stake <= 0:
            raise ValueError("stake must be positive and finite")


@dataclass(frozen=True)
class EpisodeResult:
    reward: float
    actions: tuple[int, ...]
    responses: tuple[int, ...]
    final_counts: Counts


def _validate_counts(counts: Iterable[int], k: int) -> Counts:
    c = tuple(counts)
    if len(c) != k * k or any(isinstance(x, bool) or not isinstance(x, int) or x < 0 for x in c):
        raise ValueError(f"counts must contain {k*k} non-negative integers")
    return c


def posterior_predictive(spec: AgentSpec, counts: Counts, action: int) -> tuple[float, ...]:
    k = len(spec.prior)
    if action not in range(k):
        raise ValueError("action out of range")
    row = counts[action*k:(action+1)*k]
    denom = sum(spec.prior) + sum(row)
    return tuple((spec.prior[j] + row[j]) / denom for j in range(k))


def sample_dirichlet(alpha: Sequence[float], rng: random.Random) -> tuple[float, ...]:
    draws = [rng.gammavariate(float(a), 1.0) for a in alpha]
    total = sum(draws)
    return tuple(x / total for x in draws)


def sample_categorical(probs: Sequence[float], rng: random.Random) -> int:
    u = rng.random()
    s = 0.0
    for i, p in enumerate(probs):
        s += p
        if u < s:
            return i
    return len(probs) - 1


class ArenaDeep:
    """Generative simulator with strict separation of latent and planner RNGs."""
    def __init__(self, spec: AgentSpec, seed: int = 0,
                 latent_model: Sequence[Sequence[float]] | None = None):
        self.spec = spec
        self._env_rng = random.Random(seed)
        k = len(spec.prior)
        if latent_model is None:
            self.theta_star = tuple(sample_dirichlet(spec.prior, self._env_rng) for _ in range(k))
        else:
            if len(latent_model) != k or any(len(row) != k for row in latent_model):
                raise ValueError("latent_model must be KxK")
            rows = tuple(tuple(float(x) for x in row) for row in latent_model)
            if any(any(x < 0 or not math.isfinite(x) for x in row) or abs(sum(row)-1)>1e-10 for row in rows):
                raise ValueError("each latent response row must be a probability vector")
            self.theta_star = rows
        self.reset()

    def reset(self) -> Counts:
        self.counts = (0,) * (len(self.spec.prior) ** 2)
        self.actions: list[int] = []
        self.responses: list[int] = []
        self.reward = 0.0
        return self.counts

    def step(self, action: int) -> tuple[int, float, bool]:
        k = len(self.spec.prior)
        if action not in range(k):
            raise ValueError("action out of range")
        if len(self.actions) >= self.spec.horizon:
            raise RuntimeError("episode complete")
        response = sample_categorical(self.theta_star[action], self._env_rng)
        nxt = list(self.counts)
        nxt[action*k + response] += 1
        self.counts = tuple(nxt)
        r = self.spec.stake * self.spec.payoff[action][response]
        self.reward += r
        self.actions.append(action)
        self.responses.append(response)
        return response, r, len(self.actions) == self.spec.horizon

    def result(self) -> EpisodeResult:
        return EpisodeResult(self.reward, tuple(self.actions), tuple(self.responses), self.counts)


class ExactBayesAdaptiveDP:
    """Exact finite-horizon Bayes-adaptive solver under Dirichlet conjugacy."""
    def __init__(self, spec: AgentSpec):
        self.spec = spec
        self.k = len(spec.prior)
        self._v = lru_cache(maxsize=None)(self._value)

    def _value(self, counts: Counts, remaining: int) -> float:
        if remaining == 0:
            return 0.0
        best = -float("inf")
        for a in range(self.k):
            probs = posterior_predictive(self.spec, counts, a)
            q = 0.0
            for b, p in enumerate(probs):
                nxt = list(counts)
                nxt[a*self.k+b] += 1
                q += p * (self.spec.stake*self.spec.payoff[a][b] + self._v(tuple(nxt), remaining-1))
            best = max(best, q)
        return best

    def value(self, counts: Iterable[int] | None = None, remaining: int | None = None) -> float:
        state = _validate_counts((0,)*(self.k*self.k) if counts is None else counts, self.k)
        rem = self.spec.horizon - sum(state) if remaining is None else remaining
        if isinstance(rem, bool) or not isinstance(rem, int) or rem < 0:
            raise ValueError("remaining must be a non-negative integer")
        return self._v(state, rem)

    def action_values(self, counts: Iterable[int] | None = None, remaining: int | None = None) -> tuple[float, ...]:
        state = _validate_counts((0,)*(self.k*self.k) if counts is None else counts, self.k)
        rem = self.spec.horizon - sum(state) if remaining is None else remaining
        if rem == 0:
            return (0.0,) * self.k
        out = []
        for a in range(self.k):
            q = 0.0
            for b, p in enumerate(posterior_predictive(self.spec, state, a)):
                nxt = list(state); nxt[a*self.k+b] += 1
                q += p * (self.spec.stake*self.spec.payoff[a][b] + self._v(tuple(nxt), rem-1))
            out.append(q)
        return tuple(out)

    def best_action(self, counts: Iterable[int] | None = None, remaining: int | None = None) -> int | None:
        q = self.action_values(counts, remaining)
        if not q or (remaining == 0):
            return None
        return max(range(self.k), key=lambda a: (q[a], -a))

    def solve(self) -> dict:
        t0 = time.perf_counter()
        v = self.value()
        q = self.action_values()
        return {"value": v, "root_action": max(range(self.k), key=lambda a:(q[a],-a)) if self.spec.horizon else None,
                "root_action_values": q, "states": self._v.cache_info().currsize,
                "runtime_seconds": time.perf_counter()-t0}


def b1_posterior_mean_greedy(spec: AgentSpec, counts: Counts, remaining: int) -> int:
    """One-step exact posterior-mean greedy baseline."""
    k = len(spec.prior)
    q = []
    for a in range(k):
        q.append(sum(p*r for p, r in zip(posterior_predictive(spec, counts, a), spec.payoff[a]))*spec.stake)
    return max(range(k), key=lambda a:(q[a],-a))


def posterior_predictive_rollout(spec: AgentSpec, seed: int) -> EpisodeResult:
    """Realistic policy rollout: replan greedily after every real observation."""
    rng = random.Random(seed)
    env = ArenaDeep(spec, seed=seed ^ 0x5A17)
    for _ in range(spec.horizon):
        a = b1_posterior_mean_greedy(spec, env.counts, spec.horizon-len(env.actions))
        env.step(a)
    return env.result()


def full_trajectory_root_estimator(spec: AgentSpec, root_action: int, *,
                                   posterior_samples: int, trajectories_per_sample: int,
                                   seed: int) -> dict:
    """Estimate a root action's value using full real-horizon trajectories.

    For each posterior draw, generate complete trajectories from the sampled
    latent model. The continuation replans on the simulated observation counts.
    Crucially, the true latent model is never passed to this function.
    """
    if posterior_samples < 1 or trajectories_per_sample < 1:
        raise ValueError("sample counts must be positive")
    k = len(spec.prior)
    if root_action not in range(k):
        raise ValueError("root_action out of range")
    root_rng = random.Random(seed)
    returns = []
    for _ in range(posterior_samples):
        theta_tilde = tuple(sample_dirichlet(spec.prior, root_rng) for _ in range(k))
        for _ in range(trajectories_per_sample):
            sim_rng = random.Random(root_rng.getrandbits(64))
            counts = (0,) * (k*k)
            total = 0.0
            action = root_action
            for t in range(spec.horizon):
                response = sample_categorical(theta_tilde[action], sim_rng)
                total += spec.stake * spec.payoff[action][response]
                nxt = list(counts); nxt[action*k+response] += 1
                counts = tuple(nxt)
                if t + 1 < spec.horizon:
                    action = b1_posterior_mean_greedy(spec, counts, spec.horizon-t-1)
            returns.append(total)
    mean = sum(returns)/len(returns)
    variance = sum((x-mean)**2 for x in returns)/(len(returns)-1) if len(returns)>1 else float("nan")
    return {"mean": mean, "variance": variance, "n": len(returns), "returns": returns}



def exact_b1_value_from_state(spec: AgentSpec, counts: Counts, remaining: int) -> float:
    """Exact posterior-predictive value of B1 replanning from an arbitrary state."""
    k = len(spec.prior)
    state = _validate_counts(counts, k)
    if remaining < 0 or not isinstance(remaining, int):
        raise ValueError("remaining must be a non-negative integer")

    @lru_cache(maxsize=None)
    def value(c: Counts, rem: int) -> float:
        if rem == 0:
            return 0.0
        action = b1_posterior_mean_greedy(spec, c, rem)
        total = 0.0
        for response, prob in enumerate(posterior_predictive(spec, c, action)):
            nxt = list(c)
            nxt[action*k + response] += 1
            total += prob * (spec.stake*spec.payoff[action][response] + value(tuple(nxt), rem-1))
        return total
    return value(state, remaining)


def depth_d_expectimax_action_values(spec: AgentSpec, counts: Counts, remaining: int,
                                     depth: int) -> tuple[float, ...]:
    """Exact posterior-predictive depth-d expectimax with B1 continuation leaf.

    At depth zero the declared terminal evaluator is the exact value of B1
    replanning for all remaining steps. At depth >= remaining this equals the
    exact Bayes-adaptive DP. It is an exact finite-tree baseline, not a sampled
    planner and not a claim of computational efficiency at large horizons.
    """
    k = len(spec.prior)
    state = _validate_counts(counts, k)
    if isinstance(remaining, bool) or not isinstance(remaining, int) or remaining < 0:
        raise ValueError("remaining must be a non-negative integer")
    if isinstance(depth, bool) or not isinstance(depth, int) or depth < 0:
        raise ValueError("depth must be a non-negative integer")
    if remaining == 0:
        return (0.0,) * k

    @lru_cache(maxsize=None)
    def value(c: Counts, rem: int, d: int) -> float:
        if rem == 0:
            return 0.0
        if d == 0:
            return exact_b1_value_from_state(spec, c, rem)
        best = -float("inf")
        for a in range(k):
            q = 0.0
            for b, prob in enumerate(posterior_predictive(spec, c, a)):
                nxt = list(c)
                nxt[a*k+b] += 1
                q += prob * (spec.stake*spec.payoff[a][b] + value(tuple(nxt), rem-1, d-1))
            best = max(best, q)
        return best

    out = []
    for a in range(k):
        q = 0.0
        for b, prob in enumerate(posterior_predictive(spec, state, a)):
            nxt = list(state)
            nxt[a*k+b] += 1
            q += prob * (spec.stake*spec.payoff[a][b] + value(tuple(nxt), remaining-1, max(0, depth-1)))
        out.append(q)
    return tuple(out)


def depth_d_expectimax_action(spec: AgentSpec, counts: Counts, remaining: int,
                              depth: int) -> int:
    """Deterministic tie-broken action from the depth-d expectimax baseline."""
    values = depth_d_expectimax_action_values(spec, counts, remaining, depth)
    return max(range(len(values)), key=lambda a: (values[a], -a))


def exact_b1_continuation_value(spec: AgentSpec, root_action: int) -> float:
    """Exact posterior-predictive value of a fixed root action + B1 replanning.

    This is a calibration target for `full_trajectory_root_estimator`; it is
    deliberately not the Bayes-adaptive optimal value unless B1 happens to be
    optimal at every reachable history.
    """
    k = len(spec.prior)
    if root_action not in range(k):
        raise ValueError("root_action out of range")
    @lru_cache(maxsize=None)
    def value(counts: Counts, remaining: int, forced_action: int | None) -> float:
        if remaining == 0:
            return 0.0
        action = forced_action if forced_action is not None else b1_posterior_mean_greedy(spec, counts, remaining)
        total = 0.0
        for response, p in enumerate(posterior_predictive(spec, counts, action)):
            nxt = list(counts); nxt[action*k+response] += 1
            total += p * (spec.stake*spec.payoff[action][response] + value(tuple(nxt), remaining-1, None))
        return total
    return value((0,)*(k*k), spec.horizon, root_action)

def exact_per_theta_b1_value(spec: AgentSpec, theta: Sequence[Sequence[float]]) -> float:
    """Exact expected return of B1 under a fixed latent response matrix.

    Enumerates finite response histories. Used only as a small-instance
    per-parameter oracle; theta is supplied explicitly by the evaluator.
    """
    k = len(spec.prior)
    if len(theta) != k or any(len(row) != k for row in theta):
        raise ValueError("theta must be KxK")
    rows = tuple(tuple(float(x) for x in row) for row in theta)
    if any(any(x < 0 or not math.isfinite(x) for x in row) or abs(sum(row)-1)>1e-10 for row in rows):
        raise ValueError("theta rows must be probability vectors")

    @lru_cache(maxsize=None)
    def value(counts: Counts, t: int) -> float:
        if t == spec.horizon:
            return 0.0
        action = b1_posterior_mean_greedy(spec, counts, spec.horizon-t)
        total = 0.0
        for response, prob in enumerate(rows[action]):
            nxt = list(counts)
            nxt[action*k+response] += 1
            total += prob * (spec.stake*spec.payoff[action][response] + value(tuple(nxt), t+1))
        return total

    return value((0,)*(k*k), 0)


def exact_bayes_adaptive_value_given_theta(spec: AgentSpec, theta: Sequence[Sequence[float]]) -> float:
    """Exact optimal finite-horizon value when the latent theta is revealed."""
    k = len(spec.prior)
    rows = tuple(tuple(float(x) for x in row) for row in theta)
    if len(rows) != k or any(len(row) != k for row in rows):
        raise ValueError("theta must be KxK")
    if any(any(x < 0 or not math.isfinite(x) for x in row) or abs(sum(row)-1)>1e-10 for row in rows):
        raise ValueError("theta rows must be probability vectors")

    @lru_cache(maxsize=None)
    def value(t: int) -> float:
        if t == spec.horizon:
            return 0.0
        return max(
            sum(rows[a][b] * (spec.stake*spec.payoff[a][b] + value(t+1)) for b in range(k))
            for a in range(k)
        )
    return value(0)


@dataclass(frozen=True)
class MultiAgentSpec:
    agents: tuple[AgentSpec, ...]

    def __post_init__(self):
        if not self.agents:
            raise ValueError("at least one agent is required")
        ids = [a.agent_id for a in self.agents]
        if len(set(ids)) != len(ids):
            raise ValueError("agent_id values must be unique")


def exact_decomposition_small(spec: AgentSpec, theta_draws: Sequence[Sequence[Sequence[float]]],
                              policy_values: Sequence[float]) -> dict:
    """Small-instance Monte Carlo posterior decomposition with exact conditional oracles.

    theta_draws are independent posterior draws representing theta*. policy_values
    are realized expected values of a candidate policy for the corresponding draw,
    already averaged over its private computation randomness. For an exact small
    study, callers should calculate each policy value with an exact evaluator.
    """
    if len(theta_draws) != len(policy_values) or not theta_draws:
        raise ValueError("theta_draws and policy_values must have equal non-zero length")
    ba = ExactBayesAdaptiveDP(spec).value()
    pi_vals = [exact_bayes_adaptive_value_given_theta(spec, th) for th in theta_draws]
    vpi = sum(pi_vals)/len(pi_vals)
    va = sum(float(x) for x in policy_values)/len(policy_values)
    evpi = vpi - ba
    rcomp = ba - va
    total = vpi - va
    return {
        "V_BA_exact": ba, "V_PI_posterior_mc": vpi, "V_A_posterior_mc": va,
        "EVPI_estimate": evpi, "R_comp_estimate": rcomp, "R_total_estimate": total,
        "closure_error": total-(evpi+rcomp), "posterior_draws": len(theta_draws),
        "estimand_note": "V_BA exact for prior model; V_PI and V_A posterior Monte Carlo averages."
    }


def marginal_value_per_cost(gains: Sequence[float], costs: Sequence[float],
                            minimum_share: float = 0.05) -> tuple[float, ...]:
    """Normalized non-negative marginal-gain-per-cost allocation with a floor."""
    if len(gains) != len(costs) or not gains:
        raise ValueError("gains and costs must have equal non-zero length")
    if not 0 <= minimum_share < 1/len(gains):
        raise ValueError("minimum_share must be in [0, 1/n)")
    if any((not math.isfinite(x) or x < 0) for x in gains):
        raise ValueError("gains must be finite and non-negative")
    if any((not math.isfinite(x) or x <= 0) for x in costs):
        raise ValueError("costs must be finite and positive")
    weights = [g/c for g,c in zip(gains,costs)]
    if sum(weights) == 0:
        return tuple([1/len(gains)]*len(gains))
    residual = 1-len(gains)*minimum_share
    total = sum(weights)
    return tuple(minimum_share + residual*w/total for w in weights)
