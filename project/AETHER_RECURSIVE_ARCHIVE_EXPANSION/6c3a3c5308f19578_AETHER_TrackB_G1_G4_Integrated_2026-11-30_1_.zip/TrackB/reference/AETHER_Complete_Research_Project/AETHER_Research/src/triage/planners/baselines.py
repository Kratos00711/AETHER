"""Reproducible Arena-N baselines B0–B7. T1 B8 is in :mod:`triage.planners.bamcp`."""
from __future__ import annotations
from dataclasses import dataclass
import math
import numpy as np
from numpy.typing import ArrayLike
from triage.envs.arena_n import PAYOFF, transition_state
from triage.models.dirichlet_model import DirichletOpponentModel


@dataclass(frozen=True)
class PlannerResult:
    action: int
    q_estimates: tuple[float, ...]
    simulations: int
    method: str


def _legal(legal_actions):
    actions = tuple(int(a) for a in legal_actions)
    if not actions or any(a not in range(6) for a in actions):
        raise ValueError("legal_actions must be a non-empty subset of [0,5]")
    return actions


def _q_from_model(model: ArrayLike) -> np.ndarray:
    return np.einsum("ij,ij->i", np.asarray(model, dtype=float), np.asarray(PAYOFF, dtype=float))


def _sample_returns(probabilities: np.ndarray, action: int, n: int, rng: np.random.Generator):
    outcomes = rng.choice(5, size=n, p=probabilities[action])
    return np.asarray(PAYOFF, dtype=float)[action, outcomes]


def uniform_model_action(legal_actions=(0,1,2,3,4,5)) -> PlannerResult:
    """Greedy action under a uniform-random opponent model (prediction baseline)."""
    legal = _legal(legal_actions)
    uniform = np.full((6,5), 0.2)
    q = _q_from_model(uniform)
    action = max(legal, key=lambda a: (q[a], -a))
    return PlannerResult(action, tuple(float(x) for x in q), 0, "uniform_model_greedy")


def _root_mcts(opponent_probabilities: np.ndarray, budget: int, depth: int,
               legal_actions, seed: int, state=None, method: str = "root_mcts") -> PlannerResult:
    from triage.envs.arena_n import ArenaState, legal_boss_actions, transition_state
    legal = _legal(legal_actions)
    if isinstance(budget, bool) or not isinstance(budget, int) or budget < len(legal):
        raise ValueError("budget must be an integer >= number of legal root actions")
    if isinstance(depth, bool) or not isinstance(depth, int) or depth < 1:
        raise ValueError("depth must be a positive integer")
    probs = np.asarray(opponent_probabilities, dtype=float)
    if probs.shape != (6, 5) or np.any(probs < 0) or not np.allclose(probs.sum(axis=1), 1.0):
        raise ValueError("opponent_probabilities must be a 6x5 row-stochastic matrix")
    root_state = state or ArenaState()
    rng = np.random.default_rng(seed)
    visits = np.zeros(6, dtype=int)
    totals = np.zeros(6, dtype=float)
    for simulation in range(budget):
        if simulation < len(legal):
            root_action = legal[simulation]
        else:
            total = max(1, int(visits.sum()))
            ucb = {
                a: totals[a] / visits[a] + math.sqrt(2.0 * math.log(total) / visits[a])
                if visits[a] else math.inf
                for a in legal
            }
            root_action = max(legal, key=lambda a: (ucb[a], -a))
        current = root_state
        cumulative_reward = 0.0
        action = root_action
        for _ in range(depth):
            if not legal_boss_actions(current):
                break
            opponent_action = int(rng.choice(5, p=probs[action]))
            current, reward, done = transition_state(current, action, opponent_action)
            cumulative_reward += reward
            if done:
                break
            legal_next = legal_boss_actions(current)
            if not legal_next:
                break
            action = int(rng.choice(legal_next))
        visits[root_action] += 1
        totals[root_action] += cumulative_reward
    estimates = np.full(6, np.nan)
    for a in legal:
        estimates[a] = totals[a] / visits[a]
    action = max(legal, key=lambda a: (estimates[a], -a))
    return PlannerResult(int(action), tuple(float(x) for x in estimates), budget, method)


def b0_uniform_opponent(budget: int = 256, depth: int = 4,
                        legal_actions=(0,1,2,3,4,5), seed: int = 0,
                        state=None) -> PlannerResult:
    """Root MCTS with a uniform-random opponent and uniform legal rollouts."""
    return _root_mcts(np.full((6,5), 0.2), budget, depth, legal_actions,
                      seed, state, "B0_uniform_opponent_mcts")


def b1_greedy_posterior(model: DirichletOpponentModel, legal_actions=(0,1,2,3,4,5)) -> PlannerResult:
    legal = _legal(legal_actions)
    q = _q_from_model(model.mean())
    action = max(legal, key=lambda a: (q[a], -a))
    return PlannerResult(action, tuple(float(x) for x in q), 0, "B1_greedy_posterior")


def b2_exact_expectimax(model: DirichletOpponentModel, legal_actions=None,
                        depth: int = 2, state=None) -> PlannerResult:
    """Exact finite-horizon expectimax over Arena-N state and posterior counts.

    Opponent responses are integrated under the posterior-mean categorical
    model; imagined responses update the corresponding contextual Dirichlet row.
    The finite-horizon recursion is exact for this model and transition system.
    """
    from functools import lru_cache
    from triage.envs.arena_n import ArenaState, legal_boss_actions
    if isinstance(depth, bool) or not isinstance(depth, int) or depth < 1:
        raise ValueError("depth must be a positive integer")
    root_state = state or ArenaState()
    root_legal = _legal(legal_actions if legal_actions is not None else legal_boss_actions(root_state))
    prior = tuple(float(x) for x in model.prior)
    initial_counts = tuple(int(x) for x in model.counts.ravel())

    def make_state(values):
        return ArenaState(*values)

    def state_tuple(s):
        return (s.boss_hp, s.player_hp, s.distance, s.cooldown, s.windup,
                s.phase, s.tick, s.boss_last_action, s.player_last_action)

    @lru_cache(maxsize=None)
    def value(s_values, count_values, remaining):
        s = make_state(s_values)
        if remaining == 0 or s.boss_hp == 0 or s.player_hp == 0:
            return 0.0
        counts = np.asarray(count_values, dtype=float).reshape(6, 5)
        best = float("-inf")
        for action in legal_boss_actions(s):
            alpha = np.asarray(prior) + counts[action]
            probs = alpha / alpha.sum()
            q = 0.0
            for response, probability in enumerate(probs):
                if probability <= 0:
                    continue
                nxt, reward = transition_state(s, action, response)[:2]
                updated = counts.copy()
                updated[action, response] += 1
                q += float(probability) * (
                    reward + value(state_tuple(nxt), tuple(updated.astype(int).ravel()),
                                   remaining - 1)
                )
            best = max(best, q)
        return best

    root_q = np.full(6, -np.inf)
    for action in root_legal:
        alpha = np.asarray(prior) + model.counts[action]
        probs = alpha / alpha.sum()
        q = 0.0
        for response, probability in enumerate(probs):
            nxt, reward = transition_state(root_state, action, response)[:2]
            updated = model.counts.copy()
            updated[action, response] += 1
            q += float(probability) * (
                reward + value(state_tuple(nxt), tuple(updated.astype(int).ravel()), depth - 1)
            )
        root_q[action] = q
    action = max(root_legal, key=lambda a: (root_q[a], -a))
    return PlannerResult(int(action), tuple(float(x) for x in root_q), 0,
                         f"B2_exact_expectimax_d{depth}")


def b3_fixed_budget_monte_carlo(model, budget: int, legal_actions=(0,1,2,3,4,5),
                                seed=0, depth: int = 4, state=None):
    """Fixed-budget MCTS at the posterior-mean opponent model (low/med/high budget)."""
    return _root_mcts(model.mean(), budget, depth, legal_actions, seed, state,
                      "B3_fixed_budget_mcts_posterior_mean")


def b4_sequential_halving(model, budget: int, legal_actions=(0,1,2,3,4,5), seed=0):
    """Root sequential halving using shared posterior theta samples/CRN."""
    legal = list(_legal(legal_actions))
    if isinstance(budget, bool) or not isinstance(budget, int) or budget < len(legal):
        raise ValueError("budget must be an integer >= number of legal actions")
    rng = np.random.default_rng(seed)
    alpha = model.parameters()
    payoff = np.asarray(PAYOFF, dtype=float)
    remaining = budget
    sums = np.zeros(6); counts = np.zeros(6, dtype=int)
    while len(legal) > 1 and remaining >= len(legal):
        rounds_left = max(1, int(math.ceil(math.log2(len(legal)))))
        per = max(1, remaining // (len(legal) * rounds_left))
        per = min(per, remaining // len(legal))
        # Each replicate shares a posterior theta draw and a uniform variate
        # across all active root actions (common random numbers).
        for _ in range(per):
            theta = np.stack([rng.dirichlet(alpha[a]) for a in range(6)])
            u = float(rng.random())
            for action in legal:
                response = min(int(np.searchsorted(np.cumsum(theta[action]), u, side="right")), 4)
                sums[action] += payoff[action, response]
                counts[action] += 1
        remaining -= per * len(legal)
        legal = sorted(legal, key=lambda a: (
            -(sums[a] / counts[a] if counts[a] else -math.inf), a
        ))[:max(1, (len(legal)+1)//2)]
    if remaining > 0:
        # If only one finalist remains, spend all residual samples there.
        # Otherwise spread the sub-round remainder across a seeded subset.
        selected = legal if len(legal) == 1 else list(rng.permutation(legal)[:remaining])
        for action in selected:
            theta_row = rng.dirichlet(alpha[action])
            response = int(rng.choice(5, p=theta_row))
            sums[action] += payoff[action, response]
            counts[action] += 1
        remaining -= len(selected)
    estimates = np.full(6, np.nan)
    for a in range(6):
        if counts[a]:
            estimates[a] = sums[a] / counts[a]
    action = max(legal, key=lambda a: (
        estimates[a] if np.isfinite(estimates[a]) else -math.inf, -a
    ))
    return PlannerResult(action, tuple(float(x) for x in estimates), budget,
                          "B4_sequential_halving")


def b5_kg_only(model, legal_actions=(0,1,2,3,4,5), seed=0, max_samples=256):
    """Simple-regret-only KG adaptive sampling; deliberately omits CRR."""
    from triage.planners.triage_policy import _best_kg_action
    legal = _legal(legal_actions)
    if isinstance(max_samples, bool) or not isinstance(max_samples, int) or max_samples < 0:
        raise ValueError("max_samples must be a non-negative integer")
    rng = np.random.default_rng(seed)
    p = model.mean()
    payoff = np.asarray(PAYOFF, dtype=float)
    qhat = np.einsum("ij,ij->i", p, payoff)
    sums = np.zeros(6); counts = np.zeros(6, dtype=int)
    for iteration in range(max_samples):
        action, _ = _best_kg_action(
            model, qhat, counts, legal, batch_size=1,
            seed=seed + 65537 * (iteration + 1), mc_samples=64,
        )
        response = int(rng.choice(5, p=p[action]))
        reward = float(payoff[action, response])
        sums[action] += reward
        counts[action] += 1
        qhat[action] = sums[action] / counts[action]
    action = max(legal, key=lambda a: (qhat[a], -a))
    return PlannerResult(action, tuple(float(x) for x in qhat), int(counts.sum()),
                         "B5_KG_simple_regret")


def b6_entropy_threshold(model, legal_actions=(0,1,2,3,4,5), entropy_threshold=0.75,
                         max_samples=256, seed=0):
    legal = _legal(legal_actions)
    rng = np.random.default_rng(seed)
    p = model.mean()
    entropy = model.entropy()
    budget = max(len(legal), max_samples if entropy >= entropy_threshold else len(legal))
    allocations = {a: budget // len(legal) + int(i < budget % len(legal))
                   for i, a in enumerate(legal)}
    q = np.full(6, np.nan)
    for a in legal:
        q[a] = _sample_returns(p, a, allocations[a], rng).mean()
    action = max(legal, key=lambda a: (q[a], -a))
    return PlannerResult(action, tuple(float(x) for x in q), int(sum(allocations.values())),
                         "B6_entropy_threshold")


def b7_lucb_stop(model, legal_actions=(0,1,2,3,4,5), max_samples=256, delta=0.05, seed=0):
    """Empirical-Bernstein-style confidence separation stopping heuristic."""
    legal = _legal(legal_actions)
    rng = np.random.default_rng(seed)
    p = model.mean()
    samples = {a: [] for a in legal}
    while sum(map(len, samples.values())) < max_samples:
        means = {a: float(np.mean(v)) if v else 0.0 for a,v in samples.items()}
        variances = {a: float(np.var(v, ddof=1)) if len(v)>1 else 4.0 for a,v in samples.items()}
        n = {a: max(1,len(v)) for a,v in samples.items()}
        radius = {a: math.sqrt(2*variances[a]*math.log(2*len(legal)/delta)/n[a]) +
                       3*4*math.log(2*len(legal)/delta)/n[a] for a in legal}
        best = max(legal, key=lambda a: means[a])
        other = max((a for a in legal if a != best), key=lambda a: means[a]+radius[a], default=best)
        if best == other or means[best]-radius[best] > means[other]+radius[other]:
            break
        target = min(legal, key=lambda a: (len(samples[a]), a))
        samples[target].append(float(_sample_returns(p, target, 1, rng)[0]))
    q = tuple(float(np.mean(samples[a])) if a in samples and samples[a] else math.nan for a in range(6))
    action = max(legal, key=lambda a: (q[a] if np.isfinite(q[a]) else -math.inf, -a))
    return PlannerResult(action, q, sum(map(len,samples.values())), "B7_lucb_stop")
