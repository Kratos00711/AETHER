"""Separate P5 equal-wall-clock development experiment.

Compares global heap with equal split under a fixed allocator-compute time
budget per paired scenario seed. Each completed decision epoch uses the same
simulation cap for both methods, but the faster method can complete more
epochs and therefore more decisions within the wall-clock window.
"""
from __future__ import annotations

import hashlib
import importlib.metadata
import json
import platform
from pathlib import Path
from time import perf_counter
from typing import Any

import numpy as np
import yaml

from triage import __version__ as package_version
from triage.envs.arena_n import ArenaN
from triage.planners.allocator import AgentRequest, allocate_baseline, allocate_global
from triage.experiments.run_phase5_allocator_validation import (
    _advance_to_ready, _decision_regrets, _policies, _requests,
    _reset_terminal_duels, _paired_statistics, _scenario_sequence, _seed_value,
)

METHODS = ("global_think_heap", "equal_split")


def run(config_path: str = "configs/phase5/global_allocator.yaml",
        n_seeds: int | None = None, wallclock_seconds: float | None = None,
        seed_offset: int = 0, agent_counts: list[int] | tuple[int, ...] | None = None
        ) -> dict[str, Any]:
    path = Path(config_path)
    config = yaml.safe_load(path.read_text(encoding="utf-8"))
    seed_role = str(config.get("seed_role", "development_only"))
    if seed_role not in ("development_only", "confirmatory_test"):
        raise ValueError("seed_role must be development_only or confirmatory_test")
    full_regimes = tuple(int(x) for x in config["agent_counts"])
    ns = tuple(int(x) for x in (agent_counts if agent_counts is not None else full_regimes))
    n_seeds = int(config["n_seeds"] if n_seeds is None else n_seeds)
    wallclock_seconds = float(
        config.get("equal_wallclock_seconds", 2.0)
        if wallclock_seconds is None else wallclock_seconds
    )
    batch_size = int(config["batch_size"])
    budget_per_agent = int(config["tick_budget_per_agent"])
    n_models = int(config["posterior_models"])
    mc_samples = int(config["kg_mc_samples"])
    seed_base = int(config["seed_base"])
    library = tuple(config["policy_library"])
    if n_seeds < 1 or wallclock_seconds <= 0 or seed_offset < 0:
        raise ValueError("invalid seed count, seed offset, or wall-clock budget")

    records: list[dict[str, Any]] = []
    for n_agents in ns:
        for seed_idx in range(n_seeds):
            scenario_sequence = _scenario_sequence(
                seed_base, full_regimes, n_agents, seed_idx + seed_offset,
            )
            scenario_seed = _seed_value(scenario_sequence)
            policies = _policies(n_agents, library)
            for method in METHODS:
                method_scenario_sequence = _scenario_sequence(
                    seed_base, full_regimes, n_agents, seed_idx + seed_offset,
                )
                child_sequences = method_scenario_sequence.spawn(n_agents + 1)
                agent_seed_sequences = child_sequences[:n_agents]
                epoch_seed_sequence = child_sequences[n_agents]
                initial_agent_seeds = [
                    _seed_value(agent_seed_sequences[i].spawn(1)[0])
                    for i in range(n_agents)
                ]
                env = ArenaN(
                    policies, seed=scenario_seed, deadline_budget=n_agents,
                    agent_seeds=initial_agent_seeds,
                )
                episode_counts = [0] * n_agents
                total_regret = 0.0
                decision_count = 0
                total_sims = 0
                total_reward = 0.0
                deadline_misses = 0
                epochs = 0
                idle_ticks = 0
                resets = 0
                elapsed = 0.0
                call_latencies: list[float] = []
                while elapsed < wallclock_seconds:
                    idle_ticks += _advance_to_ready(env, n_agents)
                    requests = _requests(env)
                    tick_budget = budget_per_agent * n_agents
                    method_seed = _seed_value(epoch_seed_sequence.spawn(1)[0])
                    t0 = perf_counter()
                    if method == "global_think_heap":
                        result = allocate_global(
                            requests, tick_budget, batch_size=batch_size,
                            min_batches=1, mode=str(config["mode"]),
                            lambda_c=float(config["lambda_c"]),
                            seed=method_seed,
                            n_models=n_models, mc_samples=mc_samples,
                            kg_estimator=str(config.get("kg_estimator", "mc")),
                        )
                    else:
                        result = allocate_baseline(
                            requests, tick_budget, strategy="equal_split",
                            batch_size=batch_size,
                            seed=method_seed,
                            n_models=n_models, mc_samples=mc_samples,
                            kg_estimator=str(config.get("kg_estimator", "mc")),
                        )
                    call_seconds = perf_counter() - t0
                    elapsed += call_seconds
                    call_latencies.append(call_seconds)
                    if result.spent != tick_budget:
                        raise AssertionError(
                            f"{method} spent {result.spent}, expected {tick_budget}"
                        )
                    decisions = {a.agent_id: a.action for a in result.allocations}
                    regrets = _decision_regrets(env, decisions)
                    total_regret += sum(x["regret"] for x in regrets.values())
                    decision_count += len(regrets)
                    total_sims += result.spent
                    deadline_misses += result.deadline_misses
                    events = env.tick(decisions, served_limit=n_agents)
                    total_reward += sum(e.reward for e in events)
                    resets += _reset_terminal_duels(
                        env, policies, episode_counts, agent_seed_sequences,
                    )
                    epochs += 1
                records.append({
                    "N": n_agents, "seed": scenario_seed, "method": method,
                    "target_wallclock_seconds": wallclock_seconds,
                    "actual_allocator_wallclock_seconds": elapsed,
                    "wallclock_overshoot_seconds": max(0.0, elapsed-wallclock_seconds),
                    "decision_epochs_completed": epochs,
                    "active_agent_decisions": decision_count,
                    "total_simulations": total_sims,
                    "mean_decision_regret": float(total_regret / max(1, decision_count)),
                    "total_decision_regret": float(total_regret),
                    "regret_per_allocator_second": float(total_regret / max(elapsed, 1e-12)),
                    "reward_per_allocator_second": float(total_reward / max(elapsed, 1e-12)),
                    "decisions_per_allocator_second": float(decision_count / max(elapsed, 1e-12)),
                    "simulations_per_allocator_second": float(total_sims / max(elapsed, 1e-12)),
                    "total_reward": float(total_reward),
                    "deadline_misses": deadline_misses,
                    "environment_idle_ticks": idle_ticks,
                    "episode_resets": resets,
                    "allocation_call_latency_mean_seconds": float(np.mean(call_latencies)),
                    "allocation_call_latency_median_seconds": float(np.median(call_latencies)),
                    "allocation_call_latency_p95_seconds": float(np.quantile(call_latencies, 0.95)),
                    "allocation_call_latency_p99_seconds": float(np.quantile(call_latencies, 0.99)),
                })

    comparisons: dict[str, Any] = {}
    summaries: dict[str, Any] = {}
    for n_agents in ns:
        n_key = str(n_agents)
        by_method = {
            m: {r["seed"]: r for r in records if r["N"] == n_agents and r["method"] == m}
            for m in METHODS
        }
        summaries[n_key] = {}
        for method in METHODS:
            subset = list(by_method[method].values())
            summaries[n_key][method] = {
                "runs": len(subset),
                "mean_decision_regret": float(np.mean([r["mean_decision_regret"] for r in subset])),
                "mean_decision_epochs": float(np.mean([r["decision_epochs_completed"] for r in subset])),
                "mean_active_agent_decisions": float(np.mean([r["active_agent_decisions"] for r in subset])),
                "mean_total_simulations": float(np.mean([r["total_simulations"] for r in subset])),
                "mean_actual_wallclock_seconds": float(np.mean([r["actual_allocator_wallclock_seconds"] for r in subset])),
                "mean_regret_per_second": float(np.mean([r["regret_per_allocator_second"] for r in subset])),
                "mean_reward_per_second": float(np.mean([r["reward_per_allocator_second"] for r in subset])),
                "mean_decisions_per_second": float(np.mean([r["decisions_per_allocator_second"] for r in subset])),
                "mean_simulations_per_second": float(np.mean([r["simulations_per_allocator_second"] for r in subset])),
                "mean_call_latency_median_seconds": float(np.mean([r["allocation_call_latency_median_seconds"] for r in subset])),
                "mean_call_latency_p95_seconds": float(np.mean([r["allocation_call_latency_p95_seconds"] for r in subset])),
                "mean_call_latency_p99_seconds": float(np.mean([r["allocation_call_latency_p99_seconds"] for r in subset])),
            }
        common = sorted(set(by_method["global_think_heap"]) & set(by_method["equal_split"]))
        diff_regret = [
            by_method["global_think_heap"][k]["mean_decision_regret"]
            - by_method["equal_split"][k]["mean_decision_regret"] for k in common
        ]
        diff_rate = [
            by_method["global_think_heap"][k]["regret_per_allocator_second"]
            - by_method["equal_split"][k]["regret_per_allocator_second"] for k in common
        ]
        comparisons[n_key] = {
            "global_minus_equal_split_mean_regret": _paired_statistics(diff_regret, seed_base+n_agents*17),
            "global_minus_equal_split_regret_per_second": _paired_statistics(diff_rate, seed_base+n_agents*19),
            "note": "Paired development-seed comparison under a fixed allocator-compute wall-clock window; each completed epoch uses the same simulation cap, but total simulations differ by throughput.",
        }
    # Holm correction across the N-by-metric family for the wall-clock study.
    p_entries = []
    for n_key, stats in comparisons.items():
        for metric in ("global_minus_equal_split_mean_regret",
                       "global_minus_equal_split_regret_per_second"):
            p = stats[metric].get("wilcoxon_signed_rank_p")
            if p is not None:
                p_entries.append((float(p), n_key, metric))
    p_entries.sort(key=lambda x: x[0])
    running_adjusted = 0.0
    for rank, (p_value, n_key, metric) in enumerate(p_entries):
        adjusted = min(1.0, (len(p_entries) - rank) * p_value)
        running_adjusted = max(running_adjusted, adjusted)
        comparisons[n_key][metric]["holm_adjusted_p_across_N_and_metrics"] = running_adjusted
    package_root = Path(__file__).resolve().parents[1]
    source_files = {
        "allocator.py": package_root / "planners" / "allocator.py",
        "triage_policy.py": package_root / "planners" / "triage_policy.py",
        "arena_n.py": package_root / "envs" / "arena_n.py",
        "run_phase5_equal_wallclock.py": Path(__file__).resolve(),
    }
    metadata = {
        "seed_role": seed_role,
        "test_seeds_used": seed_role == "confirmatory_test",
        "package_version": package_version,
        "seed_generation": "numpy SeedSequence.spawn hierarchy: experiment -> N regime -> scenario -> agent/episode and decision-epoch allocator streams",
        "source_sha256": {
            name: hashlib.sha256(source.read_bytes()).hexdigest()
            for name, source in source_files.items()
        },
        "python_version": platform.python_version(),
        "platform": platform.platform(),
        "cpu_model_or_architecture": platform.processor() or platform.machine(),
        "logical_cpu_count": __import__("os").cpu_count(),
        "package_versions": {
            k: importlib.metadata.version(k) for k in ("numpy", "scipy", "PyYAML")
        },
        "config_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "timed_region": "allocator call only; environment stepping and logging excluded",
    }
    return {
        "project": "AETHER",
        "framework": "TRIAGE",
        "seed_role": seed_role,
        "phase": "P5 equal-wall-clock comparison",
        "metadata": metadata,
        "config": config,
        "wallclock_seconds_per_run_target": wallclock_seconds,
        "methods": list(METHODS),
        "summaries_by_N": summaries,
        "paired_comparisons_by_N": comparisons,
        "records": records,
    }


def write_outputs(result: dict[str, Any], output_dir: str = "results/phase5") -> None:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "P5_EQUAL_WALLCLOCK_RESULTS.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf-8",
    )


if __name__ == "__main__":
    result = run()
    write_outputs(result)
    print(json.dumps({k: v for k, v in result.items() if k != "records"}, indent=2))
