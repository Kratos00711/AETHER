"""Protocol guardrails and paired development runs for AETHER v7.81.

The runner keeps one initialized agent prototype (offline initialization
proxy), then attaches a fresh FDM posterior and clears per-episode caches for
each sampled test MDP. It is still not BBRL's author-code offline-training
pipeline or binary implementation.
"""
from __future__ import annotations

from copy import copy
from dataclasses import asdict
import hashlib
import json
import math
import random
import time
from typing import Mapping

from .bayes_rl_fdm_posterior_v780 import FDMDirichletPosterior
from .bayes_rl_fdm_protocol_v780 import FDMDevelopmentProtocol, _draw_next, _make_agent


def validate_prior_test_pair(prior_distribution, test_distribution) -> None:
    """Enforce the benchmark assumption: only transition dynamics vary."""
    prior_dims = (prior_distribution.n_states, prior_distribution.n_actions)
    test_dims = (test_distribution.n_states, test_distribution.n_actions)
    if prior_dims != test_dims:
        raise ValueError("prior and test task dimensions differ")
    if prior_distribution.rewards != test_distribution.rewards:
        raise ValueError("prior and test distributions must share the known reward tensor")
    if prior_distribution.initial_state != test_distribution.initial_state:
        raise ValueError("prior and test distributions must share the initial state")


def benchmark_truncation_horizon(gamma: float, r_max: float, epsilon: float = 0.01) -> int:
    """Return T=floor(log(epsilon*(1-gamma)/R_max)/log(gamma))."""
    if isinstance(gamma, bool) or not isinstance(gamma, (int, float)) or not math.isfinite(gamma) or not 0 < gamma < 1:
        raise ValueError("gamma must be finite and in (0,1) for the BBRL truncation rule")
    if isinstance(r_max, bool) or not isinstance(r_max, (int, float)) or not math.isfinite(r_max) or r_max <= 0:
        raise ValueError("r_max must be finite and positive")
    if isinstance(epsilon, bool) or not isinstance(epsilon, (int, float)) or not math.isfinite(epsilon) or epsilon <= 0:
        raise ValueError("epsilon must be finite and positive")
    ratio = float(epsilon) * (1.0 - float(gamma)) / float(r_max)
    if ratio >= 1.0:
        return 0
    return max(0, math.floor(math.log(ratio) / math.log(float(gamma))))


def benchmark_trajectory_steps(gamma: float, r_max: float, epsilon: float = 0.01) -> int:
    """Number of rewards for the paper's inclusive sum t=0,...,T."""
    return benchmark_truncation_horizon(gamma, r_max, epsilon) + 1


def _mdp_fingerprint(test_distribution, seed: int) -> str:
    model = test_distribution.sample_transition_model(seed)
    payload = json.dumps(model, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _reset_agent_for_posterior(prototype, posterior):
    """Shallow-clone initialized algorithm shell; isolate posterior and caches."""
    agent = copy(prototype)
    agent.posterior = posterior
    if hasattr(agent, "_last_mean"):
        agent._last_mean = None
    if hasattr(agent, "_policy"):
        agent._policy = None
    if hasattr(agent, "_last_diag"):
        agent._last_diag = {}
    if hasattr(agent, "last_diagnostics"):
        agent.last_diagnostics = {}
    return agent


def run_fdm_development_v781(
    prior_distribution,
    test_distribution,
    agent_name: str,
    agent_parameters: Mapping,
    protocol: FDMDevelopmentProtocol,
):
    """Run one development agent with one-time initialization and paired IDs."""
    validate_prior_test_pair(prior_distribution, test_distribution)

    init_t0 = time.perf_counter()
    prototype_posterior = FDMDirichletPosterior.from_distribution(prior_distribution)
    prototype = _make_agent(agent_name, prototype_posterior, agent_parameters, protocol.gamma)
    offline_initialization_seconds = time.perf_counter() - init_t0

    episodes = []
    for i in range(protocol.n_mdps):
        mdp_seed = protocol.mdp_seed_base + i
        trajectory_seed = protocol.trajectory_seed_base + i
        true_model = test_distribution.sample_transition_model(mdp_seed)
        fingerprint = hashlib.sha256(
            json.dumps(true_model, separators=(",", ":"), allow_nan=False).encode("utf-8")
        ).hexdigest()

        reset_t0 = time.perf_counter()
        posterior = FDMDirichletPosterior.from_distribution(prior_distribution)
        agent = _reset_agent_for_posterior(prototype, posterior)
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
            "mdp_index": i,
            "mdp_seed": mdp_seed,
            "trajectory_seed": trajectory_seed,
            "pair_id": f"{test_distribution.name}:{i}:{mdp_seed}",
            "test_mdp_sha256": fingerprint,
            "discounted_return": discounted_return,
            "undiscounted_return": math.fsum(rewards),
            "trajectory_length": protocol.horizon,
            "online_decision_seconds": decision_seconds,
            "online_decision_seconds_total": math.fsum(decision_seconds),
            "posterior_reset_seconds": posterior_reset_seconds,
        })

    returns = [episode["discounted_return"] for episode in episodes]
    mean = math.fsum(returns) / len(returns)
    variance = math.fsum((value - mean) ** 2 for value in returns) / max(1, len(returns) - 1)
    return {
        "schema": "aether.fdm.development_run.v781",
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
        "protocol_conformance": {
            "shared_known_reward_tensor": True,
            "shared_initial_state": True,
            "one_initialized_agent_prototype": True,
            "fresh_posterior_per_test_mdp": True,
            "paired_test_mdp_fingerprints": True,
            "offline_training_on_prior": False,
            "offline_time_is_initialization_proxy": True,
            "trajectory_horizon_is_fixed_development_setting": True,
            "author_cpp_parity": False,
        },
        "limitations": [
            "offline prior training and serialized author agent files are not implemented",
            "offline timing measures Python agent-shell initialization only",
            "fixed small-N development horizon is not automatically replaced by the paper truncation rule",
            "online timings measure planning calls, not author-code trajectory wall time",
            "independent Python algorithm ports; no author C++ parity",
            "development-only; not confirmatory evidence",
        ],
    }


def run_fdm_paired_development(prior_distribution, test_distribution, agents: Mapping[str, Mapping], protocol: FDMDevelopmentProtocol):
    """Run agents on identical sampled test MDPs and verify their fingerprints."""
    validate_prior_test_pair(prior_distribution, test_distribution)
    if not agents:
        raise ValueError("at least one agent configuration is required")
    runs = {
        name: run_fdm_development_v781(prior_distribution, test_distribution, name, params, protocol)
        for name, params in agents.items()
    }
    reference = [episode["test_mdp_sha256"] for episode in next(iter(runs.values()))["episodes"]]
    for name, result in runs.items():
        candidate = [episode["test_mdp_sha256"] for episode in result["episodes"]]
        if candidate != reference:
            raise RuntimeError(f"test MDP pairing mismatch for agent {name}")
    return {
        "schema": "aether.fdm.paired_development_suite.v781",
        "status": "DEVELOPMENT_ONLY_NOT_CONFIRMATORY",
        "task": test_distribution.name,
        "prior": prior_distribution.name,
        "protocol": asdict(protocol),
        "paired_test_mdp_sha256": reference,
        "agent_order": list(agents),
        "runs": runs,
        "limitations": [
            "offline prior training is not implemented; initialization timing is a proxy",
            "fixed small-N development horizons are not the BBRL paper truncation rule unless explicitly derived",
            "independent Python algorithm ports; no author C++ parity",
            "paired MDPs do not make the run confirmatory",
        ],
    }
