"""Paired development harness for BFS3 v7.84 vs explicit-bounds v7.85."""
from __future__ import annotations
from copy import copy
from dataclasses import asdict
import hashlib
import json
import math
import random
import time
from typing import Mapping

from .bayes_rl_bfs3_conformance_v784 import BFS3FSSSVmaxVminAgentV784
from .bayes_rl_bfs3_conformance_v785 import BFS3FSSSExplicitBoundsAgentV785
from .bayes_rl_fdm_posterior_v780 import FDMDirichletPosterior
from .bayes_rl_fdm_protocol_v780 import FDMDevelopmentProtocol, _draw_next
from .bayes_rl_fdm_protocol_v782 import validate_prior_test_pair
from .bayes_rl_reference_baselines_v774 import BFS3Config


def _agent(name, posterior, params, gamma):
    config = BFS3Config(K=int(params["K"]), C=int(params["C"]), depth=int(params["depth"]),
                        gamma=gamma, max_fsss_nodes=int(params.get("max_fsss_nodes", 10000)))
    if name == "bfs3_v784":
        return BFS3FSSSVmaxVminAgentV784(posterior, config)
    if name == "bfs3_v785":
        if "v_min" not in params or "v_max" not in params:
            raise ValueError("bfs3_v785 requires explicit v_min and v_max")
        return BFS3FSSSExplicitBoundsAgentV785(
            posterior, config, v_min=float(params["v_min"]), v_max=float(params["v_max"])
        )
    raise ValueError("agent must be bfs3_v784 or bfs3_v785")


def _clone_with_posterior(prototype, posterior):
    agent = copy(prototype)
    agent.posterior = posterior
    if hasattr(agent, "last_diagnostics"):
        agent.last_diagnostics = {}
    return agent


def run_bfs3_agent_v785(prior, test, name: str, params: Mapping, protocol: FDMDevelopmentProtocol):
    validate_prior_test_pair(prior, test)
    t0 = time.perf_counter()
    prototype_posterior = FDMDirichletPosterior.from_distribution(prior)
    prototype = _agent(name, prototype_posterior, params, protocol.gamma)
    init_seconds = time.perf_counter() - t0
    episodes = []
    for i in range(protocol.n_mdps):
        mdp_seed = protocol.mdp_seed_base + i
        trajectory_seed = protocol.trajectory_seed_base + i
        true_model = test.sample_transition_model(mdp_seed)
        fingerprint = hashlib.sha256(json.dumps(true_model, separators=(",", ":"), allow_nan=False).encode()).hexdigest()
        reset_t0 = time.perf_counter()
        posterior = FDMDirichletPosterior.from_distribution(prior)
        agent = _clone_with_posterior(prototype, posterior)
        reset_seconds = time.perf_counter() - reset_t0
        rng = random.Random(trajectory_seed)
        state = test.initial_state
        discounted, undiscounted = 0.0, 0.0
        planning_seconds, diagnostics = [], []
        for step in range(protocol.horizon):
            plan_t0 = time.perf_counter()
            action = agent.plan(state, seed=trajectory_seed * 1009 + step)
            planning_seconds.append(time.perf_counter() - plan_t0)
            diagnostics.append(dict(agent.last_diagnostics))
            nxt = _draw_next(true_model[state][action], rng)
            reward = test.rewards[state][action][nxt]
            discounted += protocol.gamma ** step * reward
            undiscounted += reward
            agent.observe(state, action, nxt)
            state = nxt
        episodes.append({
            "mdp_index": i, "mdp_seed": mdp_seed, "trajectory_seed": trajectory_seed,
            "pair_id": f"{test.name}:{i}:{mdp_seed}", "test_mdp_sha256": fingerprint,
            "discounted_return": discounted, "undiscounted_return": undiscounted,
            "trajectory_length": protocol.horizon, "online_decision_seconds": planning_seconds,
            "online_decision_seconds_total": math.fsum(planning_seconds),
            "posterior_reset_seconds": reset_seconds, "planning_diagnostics": diagnostics,
        })
    scores = [e["discounted_return"] for e in episodes]
    return {
        "schema": "aether.fdm.bfs3_version_run.v785", "status": "DEVELOPMENT_ONLY_NOT_CONFIRMATORY",
        "agent": name, "agent_parameters": dict(params), "prior_distribution": prior.name,
        "test_distribution": test.name, "protocol": asdict(protocol),
        "offline_initialization_seconds": init_seconds,
        "mean_discounted_return": math.fsum(scores) / len(scores), "episodes": episodes,
        "limitations": ["small-N development-only", "offline timing is initialization proxy",
                        "independent Python pseudocode ports; no author C++ parity"],
    }


def run_bfs3_version_pair_v785(prior, test, agents: Mapping[str, Mapping], protocol: FDMDevelopmentProtocol):
    validate_prior_test_pair(prior, test)
    if set(agents) != {"bfs3_v784", "bfs3_v785"}:
        raise ValueError("comparison must include exactly bfs3_v784 and bfs3_v785")
    runs = {name: run_bfs3_agent_v785(prior, test, name, params, protocol) for name, params in agents.items()}
    reference = [e["test_mdp_sha256"] for e in runs["bfs3_v784"]["episodes"]]
    for name, result in runs.items():
        if [e["test_mdp_sha256"] for e in result["episodes"]] != reference:
            raise RuntimeError(f"paired test-MDP fingerprint mismatch for {name}")
    return {
        "schema": "aether.fdm.bfs3_version_pair.v785", "status": "DEVELOPMENT_ONLY_NOT_CONFIRMATORY",
        "task": test.name, "prior": prior.name, "protocol": asdict(protocol),
        "paired_test_mdp_sha256": reference, "runs": runs,
        "comparison_scope": "implementation diagnostics only; no statistical performance claim",
    }
