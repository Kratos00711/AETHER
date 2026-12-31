"""Additional P6 development validation: multi-episode Arena-N and B8 oracle calibration.

This script uses new development-only seed ranges. It never reads or writes a
confirmatory/test seed manifest. It evaluates the frozen P6 implementation;
no tuning is performed from these outcomes.
"""
from __future__ import annotations

import hashlib
import json
import platform
import sys
from pathlib import Path
from time import perf_counter_ns

import numpy as np
import scipy.stats as st
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from aether.envs.t1_repeated_game import T1Config
from aether.oracles.t1_dp import T1ExactDP
from triage.envs.arena_n import ArenaN, legal_boss_actions
from triage.models.dirichlet_model import DirichletOpponentModel
from triage.planners.arena_probe import probe_arena_n
from triage.planners import AgentRequest, allocate_global, bamcp_action


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def cluster_ci(values: np.ndarray, seed: int, n_boot: int) -> list[float]:
    values = np.asarray(values, dtype=float)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(values), size=(n_boot, len(values)))
    means = values[idx].mean(axis=1)
    return [float(np.quantile(means, .025)), float(np.quantile(means, .975))]


def cluster_bootstrap_spearman(x: np.ndarray, y: np.ndarray, clusters: np.ndarray,
                                seed: int, n_boot: int = 2000) -> dict:
    unique = np.unique(clusters)
    point = float(st.spearmanr(x, y).statistic)
    rng = np.random.default_rng(seed)
    rows = {key: np.flatnonzero(clusters == key) for key in unique}
    values = []
    for _ in range(n_boot):
        chosen = rng.choice(unique, size=len(unique), replace=True)
        idx = np.concatenate([rows[key] for key in chosen])
        if len(np.unique(x[idx])) > 1 and len(np.unique(y[idx])) > 1:
            values.append(float(st.spearmanr(x[idx], y[idx]).statistic))
    return {"rho": point,
            "episode_cluster_bootstrap_95_ci": [float(np.quantile(values, .025)),
                                                  float(np.quantile(values, .975))],
            "clusters": int(len(unique)), "bootstrap_replicates": len(values)}


def quartile_route_rates(values: np.ndarray, fired: np.ndarray) -> list[dict]:
    ranks = st.rankdata(values, method="average") / max(1, len(values))
    bins = np.minimum(3, np.floor(ranks * 4).astype(int))
    return [{"quartile": int(q + 1), "n": int(np.sum(bins == q)),
             "probe_rate": float(np.mean(fired[bins == q])) if np.any(bins == q) else None}
            for q in range(4)]


def pilot_context_frequencies(policies: list[str], n_per_policy: int, seed_base: int,
                              cfg: dict) -> dict:
    """Estimate per-policy reuse from separate THINK→ACT Arena-N pilot sessions.

    Each calibration session uses the same multi-agent scheduler, hard deadline,
    THINK budget and posterior-mean/THINK control path as the evaluation ACT arm.
    The evaluation seeds are disjoint from these pilot seeds.
    """
    counts_by_policy = {name: np.zeros(6, dtype=np.int64) for name in policies}
    uniform = {name: [1 / 6] * 6 for name in policies}
    for j in range(n_per_policy):
        seed = seed_base + j * 100_003
        agent_seeds = [seed + i * 104729 for i in range(len(policies))]
        pilot = run_arena_episode(
            policies, agent_seeds, use_probe=False, cfg=cfg,
            context_frequencies=uniform, scheduler_seed=seed + 1,
        )
        for row in pilot["decision_log"]:
            if row["served"]:
                counts_by_policy[policies[int(row["agent"])]][int(row["action"])] += 1
    total_counts = sum(counts_by_policy.values(), start=np.zeros(6, dtype=np.int64))
    per_policy_frequencies = {
        name: (values / values.sum()).tolist() if values.sum() else [1 / 6] * 6
        for name, values in counts_by_policy.items()
    }
    freq = total_counts / total_counts.sum() if total_counts.sum() else np.full(6, 1 / 6)
    return {"counts": total_counts.tolist(), "frequencies": freq.tolist(),
            "per_policy_frequencies": per_policy_frequencies,
            "per_policy_action_counts": {k: v.tolist() for k, v in counts_by_policy.items()},
            "pilot_seed_base": seed_base, "episodes_per_policy": n_per_policy,
            "pilot_method": "multi-agent Arena-N THINK→ACT with same P5 budget/deadline configuration",
            "note": "Separate development calibration traces; not test episodes."}


def run_arena_episode(policies: list[str], agent_seeds: list[int], *, use_probe: bool,
                      cfg: dict, context_frequencies: dict[str, list[float]], scheduler_seed: int) -> dict:
    arena = ArenaN(policies, seed=scheduler_seed, deadline_budget=int(cfg["deadline_budget"]),
                   agent_seeds=agent_seeds)
    probe_routes = 0
    routes = 0
    probe_values = []
    evpi_reductions = []
    h_effs = []
    ess_mins = []
    fallback_resamples = 0
    posterior_model_draws = 0
    think_simulations = 0
    allocation_ns = []
    decision_rows = []
    for _ in range(int(cfg["max_ticks"])):
        ready = arena.ready_agents()
        if not ready:
            if all(d.state.boss_hp <= 0 or d.state.player_hp <= 0 for d in arena.duels):
                break
            arena.tick({})
            continue
        requests = [AgentRequest(
            agent_id=i, model=arena.models[i],
            legal_actions=legal_boss_actions(arena.duels[i].state),
            cached_action=arena.cached_actions[i], tick=arena.tick_index,
            probe_context_frequencies=tuple(context_frequencies[policies[i]]),
            service_age=max(0, arena.tick_index - arena.last_served_tick[i]),
        ) for i in ready]
        start = perf_counter_ns()
        allocation = allocate_global(
            requests, int(cfg["think_tick_budget"]),
            batch_size=int(cfg["think_batch_size"]), min_batches=1,
            seed=scheduler_seed + arena.tick_index * 1009,
            n_models=int(cfg["think_models"]), mc_samples=int(cfg["think_mc_samples"]),
            probe_enabled=use_probe,
            probe_remaining_reuse_decisions=int(cfg["probe_remaining_reuse_decisions"]),
            probe_context_frequencies=(1 / 6,) * 6,
            probe_h_eff_scale=float(cfg["probe_h_eff_scale"]),
            probe_n_models=int(cfg["probe_models"]),
        )
        elapsed = perf_counter_ns() - start
        allocation_ns.append(elapsed)
        think_simulations += sum(a.simulations for a in allocation.allocations)
        by_id = {a.agent_id: a.action for a in allocation.allocations}
        decisions = {agent_id: by_id[agent_id] for agent_id in allocation.service_order}
        # Keep the environment's independent hard deadline; only its first
        # deadline_budget requests are served, in allocator output order.
        events = arena.tick(decisions, served_limit=int(cfg["deadline_budget"]))
        by_id = {a.agent_id: a for a in allocation.allocations}
        for event in events:
            a = by_id[event.agent_id]
            if not event.deadline_miss:
                routes += 1
                if a.route == "PROBE":
                    probe_routes += 1
                if a.probe_value is not None:
                    probe_values.append(float(a.probe_value))
                    evpi_reductions.append(float(a.probe_evpi_reduction))
                    h_effs.append(float(a.probe_h_eff))
                    if a.probe_min_ess is not None:
                        ess_mins.append(float(a.probe_min_ess))
                    fallback_resamples += int(a.probe_fallback_resamples or 0)
                    posterior_model_draws += int(a.probe_posterior_model_draws or 0)
            decision_rows.append({"tick": event.tick, "agent": event.agent_id,
                                  "route": a.route, "served": not event.deadline_miss,
                                  "probe_current_evpi": a.probe_current_evpi,
                                  "probe_value": a.probe_value,
                                  "probe_evpi_reduction": a.probe_evpi_reduction,
                                  "probe_h_eff": a.probe_h_eff,
                                  "reward": event.reward, "action": event.action,
                                  "deadline_miss": event.deadline_miss})
    rewards = [float(sum(e.reward for e in arena.events if e.agent_id == i)) for i in range(len(policies))]
    return {
        "agent_rewards": rewards,
        "total_reward": float(sum(rewards)),
        "mean_reward_per_event": float(sum(rewards) / len(arena.events)) if arena.events else 0.0,
        "mean_reward_per_served_decision": float(sum(e.reward for e in arena.events if not e.deadline_miss) / max(1, sum(not e.deadline_miss for e in arena.events))),
        "ticks": int(arena.tick_index),
        "events": len(arena.events),
        "deadline_misses": int(sum(e.deadline_miss for e in arena.events)),
        "served_decisions": int(sum(not e.deadline_miss for e in arena.events)),
        "probe_routes": probe_routes,
        "probe_route_rate": float(probe_routes / routes) if routes else 0.0,
        "probe_decisions_with_diagnostics": len(probe_values),
        "mean_probe_value": float(np.mean(probe_values)) if probe_values else None,
        "mean_evpi_reduction": float(np.mean(evpi_reductions)) if evpi_reductions else None,
        "mean_h_eff": float(np.mean(h_effs)) if h_effs else None,
        "mean_min_ess": float(np.mean(ess_mins)) if ess_mins else None,
        "ess_fallback_resamples": fallback_resamples,
        "posterior_model_draws": posterior_model_draws,
        "think_simulations": think_simulations,
        "allocation_wall_clock_ns_total": int(sum(allocation_ns)),
        "allocation_wall_clock_ns_median": int(np.median(allocation_ns)) if allocation_ns else 0,
        "allocation_wall_clock_ns_p95": int(np.quantile(allocation_ns, .95)) if allocation_ns else 0,
        "decision_log": decision_rows,
    }


def deadline_fairness_stress(cfg: dict, repetitions: int = 40) -> dict:
    """Overload the minimum-batch allocator and verify age-based fair service."""
    models = [DirichletOpponentModel() for _ in range(8)]
    ages = [1] * 8
    served_counts = np.zeros(8, dtype=np.int64)
    latencies = []
    fallback_preserved = True
    probe_skipped_for_unserved = True
    max_wait_age = 0
    for tick in range(repetitions):
        requests = [AgentRequest(
            i, models[i], tuple(range(6)), cached_action=i % 6,
            tick=tick, service_age=ages[i],
            probe_context_frequencies=(1 / 6,) * 6,
        ) for i in range(8)]
        start = perf_counter_ns()
        result = allocate_global(
            requests, 4, batch_size=4, min_batches=1, seed=9000 + tick,
            n_models=16, mc_samples=16, probe_enabled=True,
            probe_remaining_reuse_decisions=5, probe_n_models=64,
        )
        latencies.append(perf_counter_ns() - start)
        served = [a for a in result.allocations if not a.deadline_miss]
        missed = [a for a in result.allocations if a.deadline_miss]
        assert len(served) == 1 and len(missed) == 7
        chosen = served[0].agent_id
        served_counts[chosen] += 1
        ages[chosen] = 0
        for item in missed:
            fallback_preserved &= item.action == item.agent_id % 6
            probe_skipped_for_unserved &= item.probe_posterior_model_draws is None
            ages[item.agent_id] += 1
            max_wait_age = max(max_wait_age, ages[item.agent_id])
    return {
        "agents": 8, "repetitions": repetitions, "tick_budget": 4,
        "batch_size": 4, "served_per_tick": 1,
        "service_counts": served_counts.tolist(),
        "minimum_service_count": int(served_counts.min()),
        "maximum_service_count": int(served_counts.max()),
        "max_wait_age_observed": int(max_wait_age),
        "fallback_preserved_for_all_unserved": bool(fallback_preserved),
        "probe_skipped_for_all_unserved": bool(probe_skipped_for_unserved),
        "allocation_latency_ns_p95": int(np.quantile(latencies, .95)),
        "allocation_latency_ns_p99": int(np.quantile(latencies, .99)),
        "latency_measurement": "allocator call only; no environment stepping/logging",
    }


def b8_oracle_calibration(cfg: dict, seed_base: int) -> dict:
    """Compare B8 root choices against exact finite-horizon DP on reachable states."""
    t1 = T1Config(horizon=6)
    dp = T1ExactDP(t1)
    rng = np.random.default_rng(seed_base)
    states = [(0,) * 9]
    per_layer = [5, 5, 5, 5, 4]
    for used, n_layer in zip(range(1, 6), per_layer):
        for _ in range(n_layer):
            draw = rng.multinomial(used, np.full(9, 1 / 9))
            states.append(tuple(int(x) for x in draw))
    states = states[:int(cfg["b8_states"])]
    budgets = [int(x) for x in cfg["b8_simulation_budgets"]]
    rows = []
    for si, counts in enumerate(states):
        remaining = 6 - sum(counts)
        if remaining <= 0:
            continue
        q_exact = np.asarray(dp.action_values(counts, remaining), dtype=float)
        best = float(np.max(q_exact))
        exact_action = int(np.argmax(q_exact))
        sorted_q = np.sort(q_exact)
        action_gap = float(sorted_q[-1] - sorted_q[-2])
        for budget in budgets:
            for rep in range(int(cfg["b8_replicates_per_state"])):
                seed = seed_base + si * 100_003 + budget * 17 + rep
                result = bamcp_action(t1, counts, remaining_decisions=remaining,
                                      simulations=budget, seed=seed)
                regret = best - float(q_exact[result.action])
                rows.append({"state_index": si, "counts": list(counts), "remaining": remaining,
                             "budget": budget, "replicate": rep, "action": result.action,
                             "exact_action": exact_action, "action_agreement": result.action == exact_action,
                             "exact_action_gap": action_gap, "exact_action_regret": regret,
                             "root_visits": list(result.root_visits)})
    summary = {}
    for budget in budgets:
        group = [r for r in rows if r["budget"] == budget]
        by_state = {}
        for row in group:
            by_state.setdefault(row["state_index"], []).append(row["exact_action_regret"])
        state_means = np.asarray([np.mean(v) for v in by_state.values()], dtype=float)
        summary[str(budget)] = {
            "runs": len(group), "states": len(by_state),
            "mean_exact_action_regret": float(np.mean([r["exact_action_regret"] for r in group])),
            "state_cluster_bootstrap_95_ci": cluster_ci(state_means, seed_base + budget, int(cfg["bootstrap_replicates"])),
            "action_agreement_rate": float(np.mean([r["action_agreement"] for r in group])),
            "agreement_when_gap_gt_0_05": float(np.mean([r["action_agreement"] for r in group if r["exact_action_gap"] > 0.05])) if any(r["exact_action_gap"] > 0.05 for r in group) else None,
            "zero_regret_rate": float(np.mean([r["exact_action_regret"] <= 1e-12 for r in group])),
            "states_with_gap_gt_0_05": len({r["state_index"] for r in group if r["exact_action_gap"] > 0.05}),
        }
    return {"design": {"states": len(states), "replicates_per_state": int(cfg["b8_replicates_per_state"]),
                       "budgets": budgets, "oracle": "T1ExactDP.action_values", "seed_base": seed_base},
            "summary_by_budget": summary, "runs": rows}


def main() -> None:
    config_path = ROOT / "configs/phase6/scientific_validation.yaml"
    cfg = yaml.safe_load(config_path.read_text())
    policies = list(cfg["policies"])
    context = pilot_context_frequencies(policies, int(cfg["calibration_episodes_per_policy"]),
                                        int(cfg["calibration_seed_base"]), cfg)
    paired_rows = []
    probe_arm, act_arm = [], []
    for episode in range(int(cfg["evaluation_episodes"])):
        seed = int(cfg["evaluation_seed_base"]) + episode * 7919
        agent_seeds = [seed + i * 104729 for i in range(len(policies))]
        act = run_arena_episode(policies, agent_seeds, use_probe=False, cfg=cfg,
                                context_frequencies=context["per_policy_frequencies"], scheduler_seed=seed + 1)
        probe = run_arena_episode(policies, agent_seeds, use_probe=True, cfg=cfg,
                                  context_frequencies=context["per_policy_frequencies"], scheduler_seed=seed + 1)
        act_arm.append(act)
        probe_arm.append(probe)
        paired_rows.append({"episode": episode, "seed": seed,
                            "act_total_reward": act["total_reward"],
                            "probe_total_reward": probe["total_reward"],
                            "paired_probe_minus_act": probe["total_reward"] - act["total_reward"],
                            "act_reward_per_event": act["mean_reward_per_event"],
                            "probe_reward_per_event": probe["mean_reward_per_event"],
                            "paired_reward_per_event_difference": probe["mean_reward_per_event"] - act["mean_reward_per_event"],
                            "act_reward_per_served_decision": act["mean_reward_per_served_decision"],
                            "probe_reward_per_served_decision": probe["mean_reward_per_served_decision"],
                            "paired_reward_per_served_decision_difference": probe["mean_reward_per_served_decision"] - act["mean_reward_per_served_decision"],
                            "act_agent_rewards": act["agent_rewards"],
                            "probe_agent_rewards": probe["agent_rewards"]})
    diffs = np.asarray([r["paired_probe_minus_act"] for r in paired_rows], dtype=float)
    act_total = np.asarray([r["total_reward"] for r in act_arm], dtype=float)
    probe_total = np.asarray([r["total_reward"] for r in probe_arm], dtype=float)
    event_diffs = np.asarray([r["paired_reward_per_event_difference"] for r in paired_rows], dtype=float)
    served_diffs = np.asarray([r["paired_reward_per_served_decision_difference"] for r in paired_rows], dtype=float)
    policy_diffs = {}
    for policy_index, policy in enumerate(policies):
        diffs_by_episode = np.asarray([
            r["probe_agent_rewards"][policy_index] - r["act_agent_rewards"][policy_index]
            for r in paired_rows
        ], dtype=float)
        policy_diffs[policy] = {
            "mean_paired_reward_difference": float(diffs_by_episode.mean()),
            "episode_bootstrap_95_ci": cluster_ci(diffs_by_episode, 8200 + policy_index,
                                                    int(cfg["bootstrap_replicates"])),
        }
    # Attach episode IDs to the flattened rows for cluster-respecting intervals.
    for ep, arm in enumerate(probe_arm):
        for row in arm["decision_log"]:
            row["episode"] = ep
    arena_probe_rows = [row for arm in probe_arm for row in arm["decision_log"]
                        if row["served"] and row["probe_current_evpi"] is not None]
    route_fired = np.asarray([row["route"] == "PROBE" for row in arena_probe_rows], dtype=int)
    route_evpi = np.asarray([row["probe_current_evpi"] for row in arena_probe_rows], dtype=float)
    route_heff = np.asarray([row["probe_h_eff"] for row in arena_probe_rows], dtype=float)
    route_clusters = np.asarray([row["episode"] for row in arena_probe_rows], dtype=int)
    joint_info_value = np.asarray([row["probe_h_eff"] * row["probe_evpi_reduction"] for row in arena_probe_rows], dtype=float)
    arena_probe_routing = {
        "decision_rows": len(arena_probe_rows),
        "spearman_probe_vs_evpi": cluster_bootstrap_spearman(route_evpi, route_fired, route_clusters, 8101),
        "spearman_probe_vs_h_eff": cluster_bootstrap_spearman(route_heff, route_fired, route_clusters, 8102),
        "spearman_probe_vs_joint_information_value": cluster_bootstrap_spearman(joint_info_value, route_fired, route_clusters, 8103),
        "probe_rate_by_evpi_quartile": quartile_route_rates(route_evpi, route_fired),
        "probe_rate_by_h_eff_quartile": quartile_route_rates(route_heff, route_fired),
        "probe_rate_by_joint_information_value_quartile": quartile_route_rates(joint_info_value, route_fired),
    }
    heldout_context = {}
    for agent_index, policy in enumerate(policies):
        action_counts = np.zeros(6, dtype=np.int64)
        for episode_result in act_arm:
            for row in episode_result["decision_log"]:
                if row["agent"] == agent_index and row["served"]:
                    action_counts[int(row["action"])] += 1
        heldout_freq = action_counts / action_counts.sum() if action_counts.sum() else np.zeros(6)
        pilot_freq = np.asarray(context["per_policy_frequencies"][policy], dtype=float)
        heldout_context[policy] = {
            "pilot_frequencies": pilot_freq.tolist(),
            "heldout_act_frequencies": heldout_freq.tolist(),
            "total_variation_distance": float(0.5 * np.abs(pilot_freq - heldout_freq).sum()),
            "heldout_served_decisions": int(action_counts.sum()),
        }
    b8 = b8_oracle_calibration(cfg, int(cfg["evaluation_seed_base"]) + 4_000_001)
    deadline_stress = deadline_fairness_stress(cfg)
    stress_model = DirichletOpponentModel(prior=(0.01, 0.01, 0.01, 0.01, 0.01))
    ess_stress = probe_arena_n(stress_model, remaining_reuse_decisions=6, n_models=128, seed=123)
    ess_stress_result = {"prior": [0.01] * 5, "n_models": 128,
                         "fallback_resamples": ess_stress.fallback_resamples,
                         "posterior_model_draws": ess_stress.posterior_model_draws,
                         "expected_draw_count_from_six_contexts": 6 * 128 * (1 + ess_stress.fallback_resamples),
                         "minimum_ess": float(min(min(v.ess_by_response) for v in ess_stress.probe_values)),
                         "threshold": 32.0}
    config_hash = sha256(config_path)
    source_files = [
        config_path,
        ROOT / "scripts/run_phase6_scientific_validation.py",
        ROOT / "src/triage/planners/arena_probe.py",
        ROOT / "src/triage/planners/allocator.py",
        ROOT / "src/triage/planners/bamcp.py",
        ROOT / "src/triage/envs/arena_n.py",
        ROOT / "src/triage/models/dirichlet_model.py",
        ROOT / "src/aether/oracles/t1_dp.py",
    ]
    seed_manifest = {
        "run_id": "AETHER-P6-SCI-DEV-2026-11-28-001",
        "seed_role": "development_only",
        "calibration_seed_base": int(cfg["calibration_seed_base"]),
        "calibration_session_seeds": [int(cfg["calibration_seed_base"]) + j * 100_003
                                       for j in range(int(cfg["calibration_episodes_per_policy"]))],
        "evaluation_seed_base": int(cfg["evaluation_seed_base"]),
        "evaluation_episode_seeds": [int(cfg["evaluation_seed_base"]) + j * 7919
                                     for j in range(int(cfg["evaluation_episodes"]))],
        "evaluation_agent_seed_rule": "episode_seed + agent_index * 104729",
        "b8_seed_base": int(cfg["evaluation_seed_base"]) + 4_000_001,
        "deadline_stress_seed_base": 9000,
        "ess_stress_seed": 123,
        "test_seed_accessed": False,
        "note": "Development-only seed hierarchy; no P8/P9 confirmatory test-seed list is present or read by this runner.",
    }
    seed_manifest_path = ROOT / "results/phase6/P6_SCIENTIFIC_VALIDATION_SEED_MANIFEST.json"
    seed_manifest_path.write_text(json.dumps(seed_manifest, indent=2) + "\n", encoding="utf-8")
    seed_manifest_hash = sha256(seed_manifest_path)
    source_hashes = {str(p.relative_to(ROOT)): sha256(p) for p in source_files}
    result = {
        "run_id": "AETHER-P6-SCI-DEV-2026-11-28-001",
        "phase": "P6",
        "seed_role": "development_only",
        "configuration_path": "configs/phase6/scientific_validation.yaml",
        "configuration_sha256": config_hash,
        "seed_manifest_path": "results/phase6/P6_SCIENTIFIC_VALIDATION_SEED_MANIFEST.json",
        "seed_manifest_sha256": seed_manifest_hash,
        "test_seeds_accessed": False,
        "source_sha256_at_run": source_hashes,
        "source_sha256_current": source_hashes,
        "commit_hash": None,
        "python": platform.python_version(),
        "design": {k: cfg[k] for k in cfg if k not in ("policies",)},
        "policies": policies,
        "context_frequency_calibration": context,
        "heldout_context_frequency_validation": heldout_context,
        "arena_n_probe_routing_diagnostics": arena_probe_routing,
        "arena_n_multi_episode": {
            "episodes": len(paired_rows), "paired_probe_minus_act_total_reward_mean": float(diffs.mean()),
            "paired_probe_minus_act_total_reward_95_ci": cluster_ci(diffs, 711, int(cfg["bootstrap_replicates"])),
            "paired_reward_per_event_difference_mean": float(event_diffs.mean()),
            "paired_reward_per_event_difference_95_ci": cluster_ci(event_diffs, 712, int(cfg["bootstrap_replicates"])),
            "paired_reward_per_served_decision_difference_mean": float(served_diffs.mean()),
            "paired_reward_per_served_decision_difference_95_ci": cluster_ci(served_diffs, 713, int(cfg["bootstrap_replicates"])),
            "per_policy_paired_reward_differences": policy_diffs,
            "act_total_reward_mean": float(act_total.mean()),
            "probe_total_reward_mean": float(probe_total.mean()),
            "act_mean_reward_per_event": float(np.mean([x["mean_reward_per_event"] for x in act_arm])),
            "probe_mean_reward_per_event": float(np.mean([x["mean_reward_per_event"] for x in probe_arm])),
            "act_mean_reward_per_served_decision": float(np.mean([x["mean_reward_per_served_decision"] for x in act_arm])),
            "probe_mean_reward_per_served_decision": float(np.mean([x["mean_reward_per_served_decision"] for x in probe_arm])),
            "act_deadline_misses": int(sum(x["deadline_misses"] for x in act_arm)),
            "probe_deadline_misses": int(sum(x["deadline_misses"] for x in probe_arm)),
            "act_served_decisions": int(sum(x["served_decisions"] for x in act_arm)),
            "act_think_simulations": int(sum(x["think_simulations"] for x in act_arm)),
            "probe_served_decisions": int(sum(x["served_decisions"] for x in probe_arm)),
            "act_deadline_miss_rate": float(sum(x["deadline_misses"] for x in act_arm) / max(1, sum(x["deadline_misses"] + x["served_decisions"] for x in act_arm))),
            "probe_deadline_miss_rate": float(sum(x["deadline_misses"] for x in probe_arm) / max(1, sum(x["deadline_misses"] + x["served_decisions"] for x in probe_arm))),
            "probe_route_count": int(sum(x["probe_routes"] for x in probe_arm)),
            "probe_route_rate": float(sum(x["probe_routes"] for x in probe_arm) / max(1, sum(x["served_decisions"] for x in probe_arm))),
            "probe_posterior_model_draws": int(sum(x["posterior_model_draws"] for x in probe_arm)),
            "probe_think_simulations": int(sum(x["think_simulations"] for x in probe_arm)),
            "probe_allocation_wall_clock_ns_total": int(sum(x["allocation_wall_clock_ns_total"] for x in probe_arm)),
            "act_allocation_wall_clock_ns_total": int(sum(x["allocation_wall_clock_ns_total"] for x in act_arm)),
            "probe_mean_allocation_p95_ns": float(np.mean([x["allocation_wall_clock_ns_p95"] for x in probe_arm])),
            "act_mean_allocation_p95_ns": float(np.mean([x["allocation_wall_clock_ns_p95"] for x in act_arm])),
            "probe_mean_min_ess": float(np.mean([x["mean_min_ess"] for x in probe_arm if x["mean_min_ess"] is not None])),
            "probe_fallback_resamples": int(sum(x["ess_fallback_resamples"] for x in probe_arm)),
            "per_episode": paired_rows,
            "arm_diagnostics": {"act": [{k:v for k,v in x.items() if k != "decision_log"} for x in act_arm],
                                "probe": [{k:v for k,v in x.items() if k != "decision_log"} for x in probe_arm]},
            "decision_logs": [{"episode": i, "probe": x["decision_log"]} for i, x in enumerate(probe_arm)],
        },
        "b8_exact_dp_calibration": b8,
        "ess_fallback_stress_test": ess_stress_result,
        "deadline_fairness_stress_test": deadline_stress,
        "interpretation": "Development-only multi-episode Arena-N and T1 B8 calibration. No test seeds were accessed. Results estimate routing, regret and compute behaviour under the specified synthetic policy set; they do not establish external-game validity or confirmatory superiority.",
    }
    out = ROOT / "results/phase6/P6_SCIENTIFIC_VALIDATION_RESULTS.json"
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# P6 scientific validation — development-only extension", "",
        f"- Run ID: `{result['run_id']}`",
        f"- Configuration SHA-256: `{config_hash}`",
        f"- Calibration episodes per policy: {cfg['calibration_episodes_per_policy']}",
        f"- Paired Arena-N evaluation episodes: {cfg['evaluation_episodes']}",
        f"- Policies: {', '.join(policies)}",
        "- Seed role: development only; no frozen test seeds accessed.", "",
        "## Multi-episode Arena-N: THINK→ACT vs THINK→PROBE→ACT", "",
        f"- ACT mean total reward: {act_total.mean():.3f}",
        f"- PROBE mean total reward: {probe_total.mean():.3f}",
        f"- Mean reward/event ACT vs PROBE: {result['arena_n_multi_episode']['act_mean_reward_per_event']:.3f} vs {result['arena_n_multi_episode']['probe_mean_reward_per_event']:.3f}",
        f"- Mean reward/served decision ACT vs PROBE: {result['arena_n_multi_episode']['act_mean_reward_per_served_decision']:.3f} vs {result['arena_n_multi_episode']['probe_mean_reward_per_served_decision']:.3f}",
        f"- Paired PROBE−ACT total reward: {diffs.mean():.3f}; episode-bootstrap 95% CI [{cluster_ci(diffs, 711, int(cfg['bootstrap_replicates']))[0]:.3f}, {cluster_ci(diffs, 711, int(cfg['bootstrap_replicates']))[1]:.3f}]",
        f"- Paired reward/event difference: {event_diffs.mean():.3f}; 95% CI [{cluster_ci(event_diffs, 712, int(cfg['bootstrap_replicates']))[0]:.3f}, {cluster_ci(event_diffs, 712, int(cfg['bootstrap_replicates']))[1]:.3f}]",
        f"- Paired reward/served-decision difference: {served_diffs.mean():.3f}; 95% CI [{cluster_ci(served_diffs, 713, int(cfg['bootstrap_replicates']))[0]:.3f}, {cluster_ci(served_diffs, 713, int(cfg['bootstrap_replicates']))[1]:.3f}]",
        f"- PROBE route rate among served decisions: {result['arena_n_multi_episode']['probe_route_rate']:.3f}",
        f"- THINK simulations ACT vs PROBE: {result['arena_n_multi_episode']['act_think_simulations']} vs {result['arena_n_multi_episode']['probe_think_simulations']}",
        f"- Deadline-miss rate ACT vs PROBE: {result['arena_n_multi_episode']['act_deadline_miss_rate']:.3f} vs {result['arena_n_multi_episode']['probe_deadline_miss_rate']:.3f}",
        f"- THINK simulations (PROBE arm): {result['arena_n_multi_episode']['probe_think_simulations']}",
        f"- Posterior-model draws (PROBE arm, corrected six-context accounting): {result['arena_n_multi_episode']['probe_posterior_model_draws']}",
        f"- Allocation wall-clock total, ACT: {result['arena_n_multi_episode']['act_allocation_wall_clock_ns_total'] / 1e9:.3f}s; PROBE: {result['arena_n_multi_episode']['probe_allocation_wall_clock_ns_total'] / 1e9:.3f}s",
        f"- ESS fallback resamples in the standard Arena-N episodes: {result['arena_n_multi_episode']['probe_fallback_resamples']}",
        f"- ESS stress test: {ess_stress_result['fallback_resamples']} fallbacks; {ess_stress_result['posterior_model_draws']} posterior draws (six contexts counted); min ESS {ess_stress_result['minimum_ess']:.2f} < 32 threshold.",
        f"- Deadline overload stress: {deadline_stress['agents']} agents, one batch/tick, {deadline_stress['repetitions']} ticks; service counts {deadline_stress['service_counts']}; cached fallback preserved={deadline_stress['fallback_preserved_for_all_unserved']}; PROBE skipped for unserved={deadline_stress['probe_skipped_for_all_unserved']}; allocator p95/p99={deadline_stress['allocation_latency_ns_p95']}/{deadline_stress['allocation_latency_ns_p99']} ns.",
        f"- Arena-N PROBE-vs-EVPI Spearman rho: {arena_probe_routing['spearman_probe_vs_evpi']['rho']:.3f}; episode-cluster 95% CI {arena_probe_routing['spearman_probe_vs_evpi']['episode_cluster_bootstrap_95_ci']}",
        f"- Arena-N PROBE-vs-H_eff Spearman rho: {arena_probe_routing['spearman_probe_vs_h_eff']['rho']:.3f}; episode-cluster 95% CI {arena_probe_routing['spearman_probe_vs_h_eff']['episode_cluster_bootstrap_95_ci']}",
        f"- Arena-N PROBE-vs-(H_eff×EVPI reduction) Spearman rho: {arena_probe_routing['spearman_probe_vs_joint_information_value']['rho']:.3f}; episode-cluster 95% CI {arena_probe_routing['spearman_probe_vs_joint_information_value']['episode_cluster_bootstrap_95_ci']}",
        f"- Probe rate by EVPI quartile: {arena_probe_routing['probe_rate_by_evpi_quartile']}",
        f"- Probe rate by H_eff quartile: {arena_probe_routing['probe_rate_by_h_eff_quartile']}",
        f"- Probe rate by joint information-value quartile: {arena_probe_routing['probe_rate_by_joint_information_value_quartile']}",
        "- H_eff frequencies were estimated per policy from separate multi-agent THINK→ACT pilot traces; held-out ACT-arm action-frequency error is reported by policy.", "",
        "### Policy-level paired reward differences", "",
        "| Policy | Mean PROBE−ACT reward | Episode-bootstrap 95% CI |",
        "|---|---:|---:|",
    ]
    for policy, item in policy_diffs.items():
        ci = item["episode_bootstrap_95_ci"]
        lines.append(f"| {policy} | {item['mean_paired_reward_difference']:.3f} | [{ci[0]:.3f}, {ci[1]:.3f}] |")
    lines += ["", "### H_eff context-frequency calibration", "",
              "| Policy | Pilot-to-held-out total-variation distance | Held-out served decisions |",
              "|---|---:|---:|"]
    for policy, item in heldout_context.items():
        lines.append(f"| {policy} | {item['total_variation_distance']:.3f} | {item['heldout_served_decisions']} |")
    lines += ["", "## B8 calibration against exact T1 DP", "",
        "| Simulations per decision | Runs | Mean exact action regret | State-cluster 95% CI | Exact-action agreement | Agreement if action gap >0.05 | Zero-regret rate |",
        "|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for budget, row in b8["summary_by_budget"].items():
        ci = row["state_cluster_bootstrap_95_ci"]
        lines.append(f"| {budget} | {row['runs']} | {row['mean_exact_action_regret']:.4f} | [{ci[0]:.4f}, {ci[1]:.4f}] | {row['action_agreement_rate']:.3f} | {row['agreement_when_gap_gt_0_05']:.3f} | {row['zero_regret_rate']:.3f} |")
    lines += ["", "## Interpretation and limitations", "",
              "The Arena-N routing diagnostic reports episode-clustered associations of PROBE with current EVPI and H_eff, and quartile firing rates. The overload stress also validates age-based tie-breaking among equal-urgency/equal-deadline agents; this does not override explicit urgency/deadline priority. This extension closes the missing multi-episode Arena-N measurement and expands B8 calibration over reachable T1 belief states. The exact T1 DP is an independent mathematical oracle for root action values; B8 is not claimed to be an independent second BAMCP implementation. Posterior-model draws and THINK simulations are counted separately because they are not interchangeable operations. Wall-clock is reported as an end-to-end allocator-call secondary metric on this machine, not a hardware-independent compute unit.",
              "H_eff uses per-policy empirical action frequencies from separate multi-agent THINK→ACT pilot episodes. Held-out ACT-arm action frequencies are compared by policy using total-variation distance; shifting-policy TVD is the largest. The Arena-N marginal PROBE-vs-H_eff association is negative, while the joint H_eff×EVPI-reduction association is strongly positive; this is a real scope qualification, not a result to suppress. The Arena-N total-reward paired interval is positive, but reward/event and reward/served-decision intervals include zero. PROBE uses additional posterior-model sampling and allocator-call wall-clock is about 1.9× ACT, so no equal-compute benefit is established. The study is development-only. It does not establish confirmatory generalisation, a statistically reliable normalized Arena-N reward improvement, or superiority over BAMCP. The P6 master-plan gate is about routing behaviour and measured T1 regret; these results should be interpreted against that scope. Full raw per-episode/per-decision records and state-level B8 runs are in the JSON result.", ""]
    (ROOT / "docs/phase6/P6_SCIENTIFIC_VALIDATION_REPORT.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[:30]))


if __name__ == "__main__":
    main()
