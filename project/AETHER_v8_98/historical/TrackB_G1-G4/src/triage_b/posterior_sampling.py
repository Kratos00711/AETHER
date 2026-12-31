"""Posterior-sampled full-trajectory planner for Arena-Deep.

At each real decision the planner draws a private latent response model from
its current Dirichlet posterior, then scores each candidate root action by
Monte Carlo full-horizon trajectories. Within each simulated trajectory it
updates simulated counts and draws a fresh posterior model at every replan,
so continuation decisions are history-contingent. The environment's theta_star
is never accepted by the planner API.
"""
from __future__ import annotations
import random
from typing import Sequence
from .arena_deep import AgentSpec, ArenaDeep, Counts, posterior_predictive, sample_dirichlet, sample_categorical


def _sampled_greedy_action_from_counts(spec: AgentSpec, counts: Counts, rng: random.Random) -> int:
    k = len(spec.prior)
    theta_tilde = tuple(sample_dirichlet(
        tuple(spec.prior[j] + counts[a*k+j] for j in range(k)), rng
    ) for a in range(k))
    values = [sum(p*r for p, r in zip(theta_tilde[a], spec.payoff[a])) * spec.stake
              for a in range(k)]
    return max(range(k), key=lambda a: (values[a], -a))


def estimate_root_action_value(spec: AgentSpec, counts: Counts, remaining: int,
                               root_action: int, *, trajectories: int, seed: int) -> dict:
    """Full-trajectory posterior-sampling estimate for a forced root action.

    Simulated trajectories use fresh posterior draws at each decision and
    update only local simulated counts. The caller supplies beliefs/counts,
    never the hidden environment parameter.
    """
    k = len(spec.prior)
    if root_action not in range(k):
        raise ValueError('root_action out of range')
    if trajectories < 2 or remaining < 1:
        raise ValueError('trajectories must be >=2 and remaining >=1')
    if len(counts) != k*k or any(int(x) != x or x < 0 for x in counts):
        raise ValueError('invalid posterior counts')
    master = random.Random(seed)
    returns = []
    for _ in range(trajectories):
        rng = random.Random(master.getrandbits(64))
        c = tuple(counts)
        total = 0.0
        # One latent model is sampled for the simulated world and held fixed
        # for its complete trajectory, as in posterior root sampling.
        theta_world = tuple(sample_dirichlet(
            tuple(spec.prior[j] + c[a*k+j] for j in range(k)), rng
        ) for a in range(k))
        action = root_action
        for t in range(remaining):
            response = sample_categorical(theta_world[action], rng)
            total += spec.stake * spec.payoff[action][response]
            nxt = list(c); nxt[action*k + response] += 1; c = tuple(nxt)
            if t + 1 < remaining:
                # Fresh posterior draw at every simulated replan. The action
                # therefore depends on the simulated observation history.
                action = _sampled_greedy_action_from_counts(spec, c, rng)
        returns.append(total)
    mean = sum(returns)/len(returns)
    var = sum((x-mean)**2 for x in returns)/(len(returns)-1)
    return {'mean': mean, 'variance': var, 'n': len(returns)}


def posterior_sampled_planner_action(spec: AgentSpec, counts: Counts, remaining: int,
                                     *, trajectories_per_action: int, seed: int) -> int:
    """Choose the action with greatest independent full-trajectory MC value."""
    estimates = [estimate_root_action_value(spec, counts, remaining, a,
                    trajectories=trajectories_per_action, seed=seed)['mean']
                 for a in range(len(spec.prior))]
    return max(range(len(estimates)), key=lambda a: (estimates[a], -a))


def rollout_posterior_sampled(spec: AgentSpec, seed: int, *,
                              trajectories_per_action: int = 128) -> dict:
    """Evaluate planner in an environment; output contains no latent theta."""
    env = ArenaDeep(spec, seed=seed)
    planner_seed = seed ^ 0x6A09E667
    while len(env.actions) < spec.horizon:
        remaining = spec.horizon - len(env.actions)
        action = posterior_sampled_planner_action(
            spec, env.counts, remaining,
            trajectories_per_action=trajectories_per_action,
            seed=planner_seed + len(env.actions)*1000003)
        env.step(action)
    result = env.result()
    return {'reward': result.reward, 'actions': result.actions,
            'responses': result.responses, 'final_counts': result.final_counts}
