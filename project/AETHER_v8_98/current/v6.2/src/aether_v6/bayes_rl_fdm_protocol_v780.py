"""Development-only BBRL-style FDM runner (v7.80).

This runner keeps prior initialization, per-MDP posterior reset, planning time,
and trajectory seeds separate. It is a transparent AETHER development harness,
not a reproduction of the BBRL C++ executable or its exact output protocol.
"""
from __future__ import annotations
from dataclasses import asdict, dataclass
import math
import random
import time
from typing import Mapping

from .bayes_rl_fdm_posterior_v780 import FDMDirichletPosterior
from .bayes_rl_reference_baselines_v774 import (
    BEBConfig, BEBReferenceAgent, SBOSSConfig, SBOSSReferenceAgent,
    BFS3Config, BFS3FSSSReferenceAgent,
)


@dataclass(frozen=True)
class FDMDevelopmentProtocol:
    n_mdps: int = 3
    horizon: int = 25
    gamma: float = 0.95
    mdp_seed_base: int = 41000
    trajectory_seed_base: int = 73000
    def __post_init__(self):
        if isinstance(self.n_mdps, bool) or not isinstance(self.n_mdps, int) or self.n_mdps < 1:
            raise ValueError("n_mdps must be a positive integer")
        if isinstance(self.horizon, bool) or not isinstance(self.horizon, int) or self.horizon < 1:
            raise ValueError("horizon must be a positive integer")
        if not math.isfinite(self.gamma) or not 0 <= self.gamma < 1:
            raise ValueError("gamma must be in [0,1)")
        for name, value in (("mdp_seed_base", self.mdp_seed_base), ("trajectory_seed_base", self.trajectory_seed_base)):
            if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                raise ValueError(f"{name} must be a nonnegative integer")


def _make_agent(name, posterior, parameters, gamma):
    p = dict(parameters)
    if name == "beb_kn":
        return BEBReferenceAgent(posterior, BEBConfig(beta=float(p["beta"]), gamma=gamma))
    if name == "sboss":
        return SBOSSReferenceAgent(posterior, SBOSSConfig(epsilon=float(p["epsilon"]), delta=float(p["delta"]), gamma=gamma, max_samples_per_row=int(p.get("max_samples_per_row", 1000))))
    if name == "bfs3":
        return BFS3FSSSReferenceAgent(posterior, BFS3Config(K=int(p["K"]), C=int(p["C"]), depth=int(p["depth"]), gamma=gamma, max_fsss_nodes=int(p.get("max_fsss_nodes", 10000))))
    raise ValueError("agent must be one of: beb_kn, sboss, bfs3")


def _draw_next(probabilities, rng):
    u = rng.random(); cumulative = 0.0
    for state, probability in enumerate(probabilities):
        cumulative += probability
        if u < cumulative:
            return state
    return len(probabilities) - 1


def run_fdm_development(prior_distribution, test_distribution, agent_name: str,
                        agent_parameters: Mapping, protocol: FDMDevelopmentProtocol):
    """Run small-N development trajectories; never writes confirmatory results."""
    if (prior_distribution.n_states, prior_distribution.n_actions) != (test_distribution.n_states, test_distribution.n_actions):
        raise ValueError("prior and test task dimensions differ")
    # The prototype timing is an offline initialization proxy. Per-MDP posterior
    # resets are separately measured and are not silently folded into online time.
    t0 = time.perf_counter()
    prototype_posterior = FDMDirichletPosterior.from_distribution(prior_distribution)
    _make_agent(agent_name, prototype_posterior, agent_parameters, protocol.gamma)
    offline_initialization_seconds = time.perf_counter() - t0

    episodes = []
    for i in range(protocol.n_mdps):
        mdp_seed = protocol.mdp_seed_base + i
        trajectory_seed = protocol.trajectory_seed_base + i
        true_model = test_distribution.sample_transition_model(mdp_seed)
        reset_t0 = time.perf_counter()
        posterior = FDMDirichletPosterior.from_distribution(prior_distribution)
        agent = _make_agent(agent_name, posterior, agent_parameters, protocol.gamma)
        posterior_reset_seconds = time.perf_counter() - reset_t0
        rng = random.Random(trajectory_seed)
        state = test_distribution.initial_state
        discounted_return = 0.0
        rewards = []
        decision_seconds = []
        for step in range(protocol.horizon):
            plan_t0 = time.perf_counter()
            if agent_name == "beb_kn":
                action = agent.plan(state)
            else:
                action = agent.plan(state, seed=trajectory_seed * 1009 + step)
            decision_seconds.append(time.perf_counter() - plan_t0)
            next_state = _draw_next(true_model[state][action], rng)
            reward = test_distribution.rewards[state][action][next_state]
            rewards.append(reward)
            discounted_return += (protocol.gamma ** step) * reward
            agent.observe(state, action, next_state)
            state = next_state
        episodes.append({
            "mdp_index": i, "mdp_seed": mdp_seed, "trajectory_seed": trajectory_seed,
            "discounted_return": discounted_return, "undiscounted_return": math.fsum(rewards),
            "trajectory_length": protocol.horizon, "online_decision_seconds": decision_seconds,
            "online_decision_seconds_total": math.fsum(decision_seconds),
            "posterior_reset_seconds": posterior_reset_seconds,
        })
    returns = [e["discounted_return"] for e in episodes]
    mean = math.fsum(returns) / len(returns)
    variance = math.fsum((x - mean) ** 2 for x in returns) / max(1, len(returns) - 1)
    return {
        "schema": "aether.fdm.development_run.v780",
        "status": "DEVELOPMENT_ONLY_NOT_CONFIRMATORY",
        "agent": agent_name,
        "agent_parameters": dict(agent_parameters),
        "prior_distribution": prior_distribution.name,
        "test_distribution": test_distribution.name,
        "protocol": asdict(protocol),
        "offline_initialization_seconds": offline_initialization_seconds,
        "mean_discounted_return": mean,
        "sample_sd_discounted_return": math.sqrt(variance),
        "mean_online_decision_seconds": math.fsum(e["online_decision_seconds_total"] for e in episodes) / (len(episodes) * protocol.horizon),
        "episodes": episodes,
        "limitations": [
            "independent Python reference algorithms; no BBRL C++ binary parity",
            "offline timing is initialization proxy, not author binary offline-training measurement",
            "posterior reset time reported separately from online planning time",
            "small-N development run only; not confirmatory evidence",
        ],
    }
