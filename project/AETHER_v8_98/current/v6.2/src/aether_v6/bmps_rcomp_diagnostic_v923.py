"""Development-only finite-horizon BMPS optimal-gap diagnostic (v9.23).

The exact benchmark is the Bayes-adaptive Bellman optimum implemented by
bmps.exact_meta_dp. Candidate and exact policies are evaluated on independent
Beta(1,1) worlds and pre-generated potential-outcome streams; no evaluator
latent values are passed to either policy. This estimates the candidate's
finite-horizon Bayes-adaptive regret under the stated task, not general AETHER
R_comp and not a confirmatory comparison.
"""
from __future__ import annotations
import hashlib
import math
import numpy as np
from scipy.stats import t as student_t
from .bmps import exact_meta_dp
from .aether_bmps_adapter_v919 import choose_aether_bmps_action


def _exact_action(alpha, beta, cost, remaining):
    # remaining counts computation opportunities; DP horizon includes STOP.
    out = exact_meta_dp(alpha, beta, cost, horizon=int(remaining) + 1)
    return out["optimal_action"]


def _run_policy(theta, potential, cost, horizon, *, policy, seed,
                candidate_mc_samples):
    arms = len(theta)
    alpha = np.ones(arms, dtype=np.int64)
    beta = np.ones(arms, dtype=np.int64)
    pulls = np.zeros(arms, dtype=np.int64)
    spent = 0.0
    decision_rng = np.random.default_rng(seed)
    for step in range(horizon - 1):
        remaining = horizon - 1 - step
        if policy == "exact_bayes_adaptive":
            action = _exact_action(alpha, beta, cost, remaining)
        elif policy == "aether_one_step_evpi_candidate":
            decision_seed = int(decision_rng.integers(0, 2**32, dtype=np.uint32))
            decision = choose_aether_bmps_action(
                alpha, beta, cost, remaining,
                mc_samples=candidate_mc_samples, seed=decision_seed)
            action = decision.action
        else:
            raise ValueError(f"unknown policy: {policy}")
        if action is None:
            break
        arm = int(action)
        if arm < 0 or arm >= arms:
            raise RuntimeError("policy returned illegal arm")
        j = int(pulls[arm])
        outcome = int(potential[arm, j])
        pulls[arm] += 1
        alpha[arm] += outcome
        beta[arm] += 1 - outcome
        spent += cost
    chosen = int(np.argmax(alpha / (alpha + beta)))
    # Latent theta is used only by evaluator-side terminal scoring.
    return float(theta[chosen] - spent), int(pulls.sum()), chosen, spent


def evaluate_candidate_gap(*, episodes=256, arms=2, horizon=4, cost=0.02,
                           seed: int | None=None, candidate_mc_samples=1024,
                           manifest_rng_bindings=None,
                           manifest_root_ids: dict[str, str] | None=None,
                           legacy_rng_mode: str | None=None):
    """Paired development estimate of V*_H - V_candidate,H.

    Exact DP and candidate share each episode's latent world and potential
    outcomes (common random numbers), but have independent decision streams.
    The exact DP is solved at every visited posterior state. Evaluation worlds
    are generated independently of candidate feature-MC draws. Legacy seed use
    is blocked unless explicitly selected with
    ``legacy_rng_mode='historical_compatibility'``.
    """
    if isinstance(episodes, bool) or not isinstance(episodes, int) or episodes < 2:
        raise ValueError("episodes must be an integer >= 2")
    if isinstance(arms, bool) or not isinstance(arms, int) or arms < 2:
        raise ValueError("arms must be an integer >= 2")
    if isinstance(horizon, bool) or not isinstance(horizon, int) or horizon < 1:
        raise ValueError("horizon must be a positive integer")
    if not np.isfinite(cost) or cost < 0:
        raise ValueError("cost must be finite and non-negative")
    manifest_mode = manifest_rng_bindings is not None
    if legacy_rng_mode not in {None, "historical_compatibility"}:
        raise ValueError("legacy_rng_mode must be None or historical_compatibility")
    if manifest_mode:
        expected = {"environment", "potential_outcomes", "exact_policy", "candidate_policy"}
        if seed is not None:
            raise ValueError("seed must be None when manifest_rng_bindings are supplied")
        if legacy_rng_mode is not None:
            raise ValueError("legacy_rng_mode cannot be combined with manifest RNG bindings")
        if not isinstance(manifest_root_ids, dict) or set(manifest_root_ids) != expected:
            raise ValueError("manifest_root_ids must map environment, potential_outcomes, exact_policy, and candidate_policy")
        if any(not isinstance(v, str) or not v.strip() for v in manifest_root_ids.values()):
            raise ValueError("manifest root IDs must be non-empty strings")
        if not callable(getattr(manifest_rng_bindings, "generator", None)):
            raise TypeError("manifest_rng_bindings must provide generator(root_id, role, purpose)")
        world_rng, world_record = manifest_rng_bindings.generator(
            root_id=manifest_root_ids["environment"], role="environment", purpose="bmps-rcomp-worlds")
        potential_rng, potential_record = manifest_rng_bindings.generator(
            root_id=manifest_root_ids["potential_outcomes"], role="potential_outcomes", purpose="bmps-rcomp-potential-outcomes")
        if getattr(manifest_rng_bindings, "handoff_scope", None) != "shared_sqlite_manifest_registry":
            raise TypeError("manifest RNG bindings must durably register policy uint32 handoffs")
        if not callable(getattr(manifest_rng_bindings, "uint32_seeds", None)):
            raise TypeError("manifest_rng_bindings must provide uint32_seeds(...)")
        exact_seed_values, exact_handoff = manifest_rng_bindings.uint32_seeds(
            root_id=manifest_root_ids["exact_policy"], role="policy",
            purpose="bmps-rcomp-exact-policy-call-seeds", count=episodes)
        candidate_seed_values, candidate_handoff = manifest_rng_bindings.uint32_seeds(
            root_id=manifest_root_ids["candidate_policy"], role="policy",
            purpose="bmps-rcomp-candidate-policy-call-seeds", count=episodes)
        exact_seed_values = [int(x) for x in exact_seed_values]
        candidate_seed_values = [int(x) for x in candidate_seed_values]
        lineage = {"mode": "manifest_bound", "roots": dict(manifest_root_ids),
                   "streams": [world_record, potential_record],
                   "policy_seed_handoffs": [exact_handoff, candidate_handoff]}
    elif manifest_root_ids is not None:
        raise ValueError("manifest_root_ids require manifest_rng_bindings")
    else:
        if legacy_rng_mode != "historical_compatibility":
            raise ValueError("legacy RNG requires explicit legacy_rng_mode='historical_compatibility'")
        if not isinstance(seed, int) or isinstance(seed, bool) or seed < 0:
            raise ValueError("seed must be a non-negative integer")
        root = np.random.SeedSequence(seed)
        episode_sequences = root.spawn(episodes)
        lineage = {"mode": "legacy_seed", "seed": seed}
    if not isinstance(candidate_mc_samples, int) or isinstance(candidate_mc_samples, bool) or candidate_mc_samples < 128:
        raise ValueError("candidate_mc_samples must be an integer >= 128")

    exact_rewards, candidate_rewards, gaps = [], [], []
    exact_computations, candidate_computations = [], []
    exact_seeds: list[int] = []
    candidate_seeds: list[int] = []
    if manifest_mode:
        if len(set(exact_seed_values)) != episodes or len(set(candidate_seed_values)) != episodes:
            raise RuntimeError("duplicate manifest-bound policy uint32 seed")
        if set(exact_seed_values) & set(candidate_seed_values):
            raise RuntimeError("exact and candidate policy seeds collide in manifest-bound diagnostic")
        exact_seed_iter = iter(exact_seed_values)
        candidate_seed_iter = iter(candidate_seed_values)
    for episode_index in range(episodes):
        if manifest_mode:
            theta = world_rng.beta(1.0, 1.0, size=arms)
            potential = potential_rng.random((arms, horizon)) < theta[:, None]
            exact_seed = next(exact_seed_iter)
            candidate_seed = next(candidate_seed_iter)
        else:
            world_ss, potential_ss, exact_decision_ss, candidate_decision_ss = episode_sequences[episode_index].spawn(4)
            theta = np.random.default_rng(world_ss).beta(1.0, 1.0, size=arms)
            potential = np.random.default_rng(potential_ss).random((arms, horizon)) < theta[:, None]
            exact_seed = int(np.random.default_rng(exact_decision_ss).integers(0, 2**32, dtype=np.uint32))
            candidate_seed = int(np.random.default_rng(candidate_decision_ss).integers(0, 2**32, dtype=np.uint32))
        exact_seeds.append(exact_seed)
        candidate_seeds.append(candidate_seed)
        exact = _run_policy(theta, potential, cost, horizon,
                            policy="exact_bayes_adaptive", seed=exact_seed,
                            candidate_mc_samples=candidate_mc_samples)
        candidate = _run_policy(theta, potential, cost, horizon,
                                policy="aether_one_step_evpi_candidate", seed=candidate_seed,
                                candidate_mc_samples=candidate_mc_samples)
        exact_rewards.append(exact[0]); candidate_rewards.append(candidate[0])
        gaps.append(exact[0] - candidate[0])
        exact_computations.append(exact[1]); candidate_computations.append(candidate[1])

    if manifest_mode:
        if len(set(exact_seeds)) != episodes or len(set(candidate_seeds)) != episodes:
            raise RuntimeError("duplicate uint32 policy seed in manifest-bound diagnostic")
        if set(exact_seeds) & set(candidate_seeds):
            raise RuntimeError("exact and candidate policy seeds collide in manifest-bound diagnostic")
        lineage["exact_policy_seed_manifest_sha256"] = hashlib.sha256(
            np.asarray(exact_seeds, dtype="<u4").tobytes()).hexdigest()
        lineage["candidate_policy_seed_manifest_sha256"] = hashlib.sha256(
            np.asarray(candidate_seeds, dtype="<u4").tobytes()).hexdigest()
        lineage["bindings_audit"] = manifest_rng_bindings.audit_record()

    gaps_arr = np.asarray(gaps, dtype=float)
    mean_gap = float(gaps_arr.mean())
    se = float(gaps_arr.std(ddof=1) / math.sqrt(episodes))
    critical = float(student_t.ppf(0.975, episodes - 1))
    exact_dp = exact_meta_dp([1] * arms, [1] * arms, cost, horizon)
    return {
        "classification": "development_only_finite_horizon_candidate_gap_not_confirmatory",
        "estimand": "V_exact_Bayes_adaptive_H_minus_V_candidate_H",
        "task": {"prior": "independent Beta(1,1) per arm", "likelihood": "Bernoulli",
                  "arms": arms, "total_metalevel_actions_including_STOP": horizon,
                  "maximum_computations": horizon - 1, "computation_cost": float(cost),
                  "terminal_reward": "latent mean of arm with largest posterior mean",
                  "net_reward": "terminal latent mean minus computation costs"},
        "episodes": episodes, "seed": seed, "rng_lineage": lineage,
        "candidate_mc_samples_per_decision": candidate_mc_samples,
        "exact_initial_bellman_value": float(exact_dp["value"]),
        "exact_policy_mean_evaluation_reward": float(np.mean(exact_rewards)),
        "candidate_mean_evaluation_reward": float(np.mean(candidate_rewards)),
        "paired_gap_mean": mean_gap,
        "paired_gap_standard_error": se,
        "paired_gap_95pct_t_interval": [mean_gap - critical * se, mean_gap + critical * se],
        "mean_exact_computations": float(np.mean(exact_computations)),
        "mean_candidate_computations": float(np.mean(candidate_computations)),
        "coupling": "shared evaluator latent worlds and pre-generated per-arm potential outcomes; independent policy decision streams",
        "policy_information": "posterior alpha/beta, cost, remaining computation horizon",
        "latent_information_access_by_policies": False,
        "limitations": [
            "Monte Carlo evaluation uncertainty is represented by a paired t interval.",
            "Candidate action values use finite Monte Carlo feature estimates and can be decision-unstable near its threshold.",
            "This task-specific finite-horizon Bayes-adaptive gap is not automatically the registered general AETHER R_comp.",
            "No EVPI + R_comp decomposition closure is asserted.",
            "No confirmatory seeds, superiority claims, or external-validity claims are produced."
        ]
    }
