"""Manifest-bound BMPS vs bounded-depth-2 development episode (v9.47).

This runner implements the v9.28 local depth-2 candidate, not the one-step
EVPI adapter and not a claim that the complete THINK–PROBE–ACT framework is
implemented. Both methods receive the same latent world and per-arm potential
outcomes. It is development-only and never creates seed roots.
"""
from __future__ import annotations

import hashlib
import numpy as np

from .bmps import bmps_multi_action
from .bmps_bounded_lookahead_v926 import choose_bounded_lookahead_action


def run_paired_manifest_bound_depth2_development_episode_v947(
    bindings, *, environment_root_id: str, potential_root_id: str,
    bmps_policy_root_id: str, arms: int = 3, horizon: int = 8,
    cost: float = 0.02, bmps_weights=(1/3, 1/3, 1/3, 1.0),
    mc_samples: int = 2048, max_states: int = 100_000,
) -> dict:
    """Run one paired episode on one shared Beta-Bernoulli world.

    The BMPS policy gets registered uint32 decision seeds. The bounded-depth-2
    policy is deterministic and uses no random stream. Environment and
    potential-outcome roots are issued once and shared across both policies.
    """
    for name, value, minimum in (("arms", arms, 2), ("horizon", horizon, 2),
                                ("mc_samples", mc_samples, 128),
                                ("max_states", max_states, 1)):
        if isinstance(value, (bool, np.bool_)) or not isinstance(value, (int, np.integer)) or value < minimum:
            raise ValueError(f"{name} must be an integer >= {minimum}")
    if not np.isfinite(cost) or cost <= 0:
        raise ValueError("cost must be finite and positive")
    if getattr(bindings, "handoff_scope", None) != "shared_sqlite_manifest_registry":
        raise TypeError("bindings must use the process-shared v9.44 handoff registry")

    world_rng, world_record = bindings.generator(
        root_id=environment_root_id, role="environment", purpose="depth2-paired-world")
    potential_rng, potential_record = bindings.generator(
        root_id=potential_root_id, role="potential_outcomes", purpose="depth2-paired-potential-outcomes")
    theta = world_rng.beta(1.0, 1.0, size=int(arms))
    potential = potential_rng.random((int(arms), int(horizon))) < theta[:, None]

    def run_bmps():
        alpha = np.ones(int(arms), dtype=int); beta = np.ones(int(arms), dtype=int)
        pulls = np.zeros(int(arms), dtype=int); n = 0; spent = 0.0
        while n < int(horizon) - 1:
            decision_seed, _ = bindings.uint32_seed(
                root_id=bmps_policy_root_id, role="policy",
                purpose=f"depth2-panel-bmps-decision-{n}")
            action, scores = bmps_multi_action(
                alpha, beta, float(cost), bmps_weights,
                mc_samples=int(mc_samples), seed=decision_seed,
                horizon=int(horizon))
            if action is None:
                break
            arm = int(action)
            if not 0 <= arm < int(arms):
                raise RuntimeError("BMPS returned an illegal arm")
            y = int(potential[arm, pulls[arm]])
            pulls[arm] += 1; alpha[arm] += y; beta[arm] += 1-y
            n += 1; spent += float(cost)
        return _score(theta, alpha, beta, pulls, n, spent), {"alpha": alpha, "beta": beta}

    def run_depth2():
        alpha = np.ones(int(arms), dtype=int); beta = np.ones(int(arms), dtype=int)
        pulls = np.zeros(int(arms), dtype=int); n = 0; spent = 0.0
        decisions = []
        while n < int(horizon) - 1:
            decision = choose_bounded_lookahead_action(
                alpha, beta, float(cost), int(horizon) - 1 - n,
                lookahead_depth=2, max_states=int(max_states))
            decisions.append({k: decision[k] for k in
                ("action_label", "bounded_value", "states_expanded", "lookahead_depth_used")})
            if decision["action"] is None:
                break
            arm = int(decision["action"])
            if not 0 <= arm < int(arms):
                raise RuntimeError("depth-2 policy returned an illegal arm")
            y = int(potential[arm, pulls[arm]])
            pulls[arm] += 1; alpha[arm] += y; beta[arm] += 1-y
            n += 1; spent += float(cost)
        return _score(theta, alpha, beta, pulls, n, spent), {"alpha": alpha, "beta": beta, "decisions": decisions}

    bmps_result, bmps_state = run_bmps()
    depth2_result, depth2_state = run_depth2()
    world_hash = hashlib.sha256(
        np.asarray(theta, dtype="<f8").tobytes()
        + np.asarray(potential, dtype=np.uint8).tobytes()).hexdigest()
    return {
        "bmps": bmps_result, "bounded_depth2_candidate": depth2_result,
        "posterior_states": {
            "bmps_alpha": bmps_state["alpha"].tolist(),
            "bmps_beta": bmps_state["beta"].tolist(),
            "depth2_alpha": depth2_state["alpha"].tolist(),
            "depth2_beta": depth2_state["beta"].tolist(),
        },
        "depth2_decisions": depth2_state["decisions"],
        "shared_world": True, "shared_per_arm_potential_outcomes": True,
        "evaluation_world_sha256": world_hash,
        "rng_lineage": {"environment": world_record,
                        "potential_outcomes": potential_record,
                        "bindings_audit": bindings.audit_record()},
        "classification": "development_only_bmps_vs_bounded_depth2_paired_episode_not_confirmatory",
        "method_scope": "BMPS feature-linear policy vs local bounded Bellman lookahead depth 2; not full THINK-PROBE-ACT",
    }


def _score(theta, alpha, beta, pulls, computations, cost_spent):
    means = alpha / (alpha + beta)
    selected = int(np.argmax(means))
    posterior_reward = float(means[selected]); latent_reward = float(theta[selected])
    return {
        "posterior_expected_reward": posterior_reward,
        "latent_world_expected_reward": latent_reward,
        "posterior_expected_net_reward": posterior_reward - float(cost_spent),
        "latent_world_net_reward": latent_reward - float(cost_spent),
        "computations": int(computations), "cost_spent": float(cost_spent),
        "chosen_arm": selected, "pulls_per_arm": pulls.tolist(),
        "reward_semantics": "two terminal expectation metrics for the posterior-selected arm; no sampled terminal reward",
    }
