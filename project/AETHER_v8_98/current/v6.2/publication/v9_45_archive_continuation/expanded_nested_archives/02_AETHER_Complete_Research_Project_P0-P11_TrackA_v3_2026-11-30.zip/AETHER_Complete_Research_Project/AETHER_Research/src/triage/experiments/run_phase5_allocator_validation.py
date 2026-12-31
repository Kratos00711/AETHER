"""P5 sustained Arena-N allocation validation (development seeds only).

Each run executes a fixed number of decision epochs. Each epoch receives the
same hard simulation budget for every method. Terminal duels are respawned with
deterministic episode seeds while the agent's learned posterior is retained,
so the allocator is exercised repeatedly rather than idling after the first
short duel. This is a P5 workload wrapper; it does not alter Arena-N itself.
"""
from __future__ import annotations

import gzip
import hashlib
import importlib.metadata
import json
import os
import platform
from pathlib import Path
from time import perf_counter
from typing import Any
from collections import defaultdict

import numpy as np
import yaml
from scipy.stats import t as student_t, wilcoxon

from triage import __version__ as package_version
from triage.envs.arena_n import (
    ArenaDuel, ArenaN, POLICY_NAMES, legal_boss_actions,
    player_policy_distribution, PAYOFF,
)
from triage.planners.allocator import (
    ALLOCATION_BASELINES, AgentRequest, allocate_baseline, allocate_global,
)

METHODS = ("global_think_heap",) + ALLOCATION_BASELINES
BOOTSTRAP_REPLICATES = 20_000


def _jain(values: list[int]) -> float:
    x = np.asarray(values, dtype=float)
    if x.size == 0 or np.sum(x * x) == 0:
        return 0.0
    return float(x.sum() ** 2 / (len(x) * np.sum(x * x)))


def _policies(n: int, library: tuple[str, ...]) -> tuple[str, ...]:
    return tuple(library[i % len(library)] for i in range(n))


def _seed_value(sequence: np.random.SeedSequence) -> int:
    words = sequence.generate_state(2, dtype=np.uint32)
    return int(words[0]) | (int(words[1]) << 32)


def _scenario_sequence(seed_base: int, regimes: tuple[int, ...],
                       n_agents: int, seed_index: int) -> np.random.SeedSequence:
    """Stable SeedSequence.spawn hierarchy: experiment → N regime → scenario."""
    if n_agents not in regimes:
        raise ValueError(f"N={n_agents} is not in the configured regime list")
    experiment_sequence = np.random.SeedSequence(seed_base).spawn(1)[0]
    regime_sequences = experiment_sequence.spawn(len(regimes))
    regime_sequence = regime_sequences[regimes.index(n_agents)]
    return regime_sequence.spawn(seed_index + 1)[seed_index]


def _requests(env: ArenaN) -> list[AgentRequest]:
    requests = []
    for i in env.ready_agents():
        duel = env.duels[i]
        urgency = float(10 - duel.state.player_hp)
        requests.append(AgentRequest(
            agent_id=i, model=env.models[i],
            legal_actions=legal_boss_actions(duel.state),
            urgency=urgency, deadline=env.tick_index + 1,
            cached_action=env.cached_actions[i], tick=env.tick_index,
        ))
    return requests


def _decision_regrets(env: ArenaN, decisions: dict[int, int]) -> dict[int, dict[str, Any]]:
    result: dict[int, dict[str, Any]] = {}
    for agent_id, action in decisions.items():
        duel = env.duels[agent_id]
        legal = legal_boss_actions(duel.state)
        if not legal:
            continue
        true_q = {
            a: float(np.dot(
                np.asarray(PAYOFF[a], dtype=float),
                player_policy_distribution(
                    duel.policy, duel.state, a, shift_at=duel.shift_at,
                ),
            ))
            for a in legal
        }
        oracle_action = max(legal, key=lambda a: (true_q[a], -a))
        regret = max(0.0, max(true_q.values()) - true_q[action])
        result[agent_id] = {
            "regret": float(regret),
            "oracle_action": int(oracle_action),
            "true_q": {str(k): float(v) for k, v in true_q.items()},
        }
    return result


def _reset_terminal_duels(env: ArenaN, policies: tuple[str, ...],
                          episode_counts: list[int],
                          agent_seed_sequences: list[np.random.SeedSequence]) -> int:
    resets = 0
    for i, duel in enumerate(env.duels):
        if duel.state.boss_hp <= 0 or duel.state.player_hp <= 0:
            episode_counts[i] += 1
            episode_seed = _seed_value(agent_seed_sequences[i].spawn(1)[0])
            env.duels[i] = ArenaDuel(policies[i], seed=episode_seed)
            env.cached_actions[i] = 0
            env.next_ready[i] = env.tick_index
            resets += 1
    return resets


def _advance_to_ready(env: ArenaN, n_agents: int) -> int:
    idle_ticks = 0
    while not env.ready_agents():
        env.tick({}, served_limit=n_agents)
        idle_ticks += 1
    return idle_ticks


def _paired_statistics(differences: list[float], seed: int) -> dict[str, Any]:
    d = np.asarray(differences, dtype=float)
    n = int(d.size)
    if n == 0:
        return {"paired_runs": 0}
    mean = float(d.mean())
    sd = float(d.std(ddof=1)) if n > 1 else None
    if n > 1:
        rng = np.random.default_rng(seed)
        indices = rng.integers(0, n, size=(BOOTSTRAP_REPLICATES, n))
        boot_means = d[indices].mean(axis=1)
        ci = [float(x) for x in np.quantile(boot_means, [0.025, 0.975])]
        if np.allclose(d, 0.0):
            p_value = 1.0
        else:
            try:
                p_value = float(wilcoxon(d, zero_method="wilcox",
                                         alternative="two-sided").pvalue)
            except ValueError:
                p_value = 1.0
        dz = float(mean / sd) if sd and sd > 0 else None
    else:
        ci = None
        p_value = None
        dz = None
    return {
        "paired_runs": n,
        "mean_difference_global_minus_baseline": mean,
        "paired_difference_sd": sd,
        "paired_bootstrap_95_ci": ci,
        "cohens_dz_paired": dz,
        "wilcoxon_signed_rank_p": p_value,
        "global_lower_regret_fraction": float(np.mean(d < 0)),
        "difference_definition": "global mean decision regret minus baseline mean decision regret; negative favours global",
    }


def _holm_adjust(comparisons: dict[str, dict[str, dict[str, Any]]]) -> None:
    entries = []
    for n_key, by_baseline in comparisons.items():
        for baseline, stats in by_baseline.items():
            p = stats.get("wilcoxon_signed_rank_p")
            if p is not None:
                entries.append((float(p), n_key, baseline))
    entries.sort(key=lambda x: x[0])
    m = len(entries)
    running = 0.0
    for rank, (p, n_key, baseline) in enumerate(entries):
        adjusted = min(1.0, (m - rank) * p)
        running = max(running, adjusted)
        comparisons[n_key][baseline]["holm_adjusted_p_across_all_N_and_baselines"] = running


def _required_n_for_precision(mean_effect: float, paired_sd: float,
                              relative_half_width: float = 0.10,
                              minimum_n: int = 30) -> int | None:
    if not np.isfinite(mean_effect) or not np.isfinite(paired_sd):
        return None
    target = relative_half_width * abs(mean_effect)
    if target <= 0:
        return None
    if paired_sd == 0:
        return minimum_n
    n = minimum_n
    while n <= 2_000_000:
        half_width = float(student_t.ppf(0.975, n - 1) * paired_sd / np.sqrt(n))
        if half_width <= target:
            return n
        n = max(n + 1, int(n * 1.12))
    return None



def summarize_records(records: list[dict[str, Any]], ns: tuple[int, ...],
                      seed_base: int) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    summaries: dict[str, Any] = {}
    paired_comparisons: dict[str, dict[str, Any]] = {}
    precision: dict[str, Any] = {}
    for n_agents in ns:
        n_key = str(n_agents)
        summaries[n_key] = {}
        by_method: dict[str, dict[int, dict[str, Any]]] = {}
        for method in METHODS:
            subset = [r for r in records if r["N"] == n_agents and r["method"] == method]
            by_method[method] = {r["seed"]: r for r in subset}
            values = np.asarray([r["mean_decision_regret"] for r in subset], dtype=float)
            summaries[n_key][method] = {
                "runs": len(subset),
                "mean_decision_regret": float(values.mean()) if len(values) else None,
                "sd_across_seed_runs": float(values.std(ddof=1)) if len(values) > 1 else None,
                "mean_simulations_per_run": float(np.mean([r["total_simulations"] for r in subset])) if subset else None,
                "exact_budget_runs": int(sum(bool(r["exact_simulation_budget"]) for r in subset)),
                "mean_jain_simulation_fairness": float(np.mean([r["mean_jain_simulation_fairness"] for r in subset])) if subset else None,
                "mean_active_agent_decisions": float(np.mean([r["active_agent_decisions"] for r in subset])) if subset else None,
                "mean_episode_resets": float(np.mean([r["episode_resets"] for r in subset])) if subset else None,
                "mean_wallclock_seconds": float(np.mean([r["wallclock_seconds"] for r in subset])) if subset else None,
                "mean_allocation_call_latency_mean_seconds": float(np.mean([r["allocation_call_latency_mean_seconds"] for r in subset])) if subset else None,
                "mean_allocation_call_latency_median_seconds": float(np.mean([r["allocation_call_latency_median_seconds"] for r in subset])) if subset else None,
                "mean_allocation_call_latency_p95_seconds": float(np.mean([r["allocation_call_latency_p95_seconds"] for r in subset])) if subset else None,
                "mean_allocation_call_latency_p99_seconds": float(np.mean([r["allocation_call_latency_p99_seconds"] for r in subset])) if subset else None,
                "mean_deadline_misses": float(np.mean([r["deadline_misses"] for r in subset])) if subset else None,
            }
        paired_comparisons[n_key] = {}
        global_runs = by_method["global_think_heap"]
        for baseline in ALLOCATION_BASELINES:
            baseline_runs = by_method[baseline]
            common = sorted(set(global_runs) & set(baseline_runs))
            diffs = [
                global_runs[k]["mean_decision_regret"] - baseline_runs[k]["mean_decision_regret"]
                for k in common
            ]
            paired_comparisons[n_key][baseline] = _paired_statistics(
                diffs, seed=seed_base + n_agents * 1009 + METHODS.index(baseline),
            )
            paired_comparisons[n_key][baseline]["mean_simulation_difference"] = float(np.mean([
                global_runs[k]["total_simulations"] - baseline_runs[k]["total_simulations"]
                for k in common
            ])) if common else None
        equal_stats = paired_comparisons[n_key]["equal_split"]
        mean_effect = equal_stats.get("mean_difference_global_minus_baseline")
        sd_effect = equal_stats.get("paired_difference_sd")
        precision[n_key] = {
            "observed_paired_seeds": len(by_method["global_think_heap"]),
            "primary_comparison": "global_think_heap minus equal_split",
            "relative_95pct_ci_half_width_target": 0.10,
            "required_total_seeds_estimated_from_observed_paired_sd": (
                _required_n_for_precision(mean_effect, sd_effect)
                if mean_effect is not None and sd_effect is not None else None
            ),
            "precision_target_met_at_current_n": False,
            "note": "Required n is re-estimated from the observed paired development-seed SD; it is a planning estimate, not a guarantee.",
        }
        ci = equal_stats.get("paired_bootstrap_95_ci")
        if ci and mean_effect is not None and abs(mean_effect) > 0:
            precision[n_key]["observed_bootstrap_half_width"] = float((ci[1] - ci[0]) / 2)
            precision[n_key]["target_half_width"] = float(0.10 * abs(mean_effect))
            precision[n_key]["precision_target_met_at_current_n"] = (
                precision[n_key]["observed_bootstrap_half_width"]
                <= precision[n_key]["target_half_width"]
            )
    _holm_adjust(paired_comparisons)
    return summaries, paired_comparisons, precision


def run(config_path: str = "configs/phase5/global_allocator.yaml",
        n_seeds: int | None = None, ticks: int | None = None,
        include_decision_log: bool = True, seed_offset: int = 0,
        agent_counts: list[int] | tuple[int, ...] | None = None) -> dict[str, Any]:
    config_path_obj = Path(config_path)
    config = yaml.safe_load(config_path_obj.read_text(encoding="utf-8"))
    seed_role = str(config.get("seed_role", "development_only"))
    if seed_role not in ("development_only", "confirmatory_test"):
        raise ValueError("seed_role must be development_only or confirmatory_test")
    full_regimes = tuple(int(x) for x in config["agent_counts"])
    ns = tuple(int(x) for x in (agent_counts if agent_counts is not None else full_regimes))
    n_seeds = int(config["n_seeds"] if n_seeds is None else n_seeds)
    ticks = int(config["ticks"] if ticks is None else ticks)
    batch_size = int(config["batch_size"])
    budget_per_agent = int(config["tick_budget_per_agent"])
    n_models = int(config["posterior_models"])
    mc_samples = int(config["kg_mc_samples"])
    seed_base = int(config["seed_base"])
    library = tuple(config["policy_library"])
    if not library or any(p not in POLICY_NAMES for p in library):
        raise ValueError("unknown or empty policy_library")
    if any(n < 1 for n in ns) or n_seeds < 1 or ticks < 1:
        raise ValueError("invalid N, seed, or tick configuration")
    if isinstance(seed_offset, bool) or not isinstance(seed_offset, int) or seed_offset < 0:
        raise ValueError("seed_offset must be a non-negative integer")
    if batch_size < 1 or budget_per_agent < batch_size:
        raise ValueError("tick budget per agent must cover at least one batch")
    if any((budget_per_agent * n) % batch_size for n in ns):
        raise ValueError("every per-epoch simulation budget must be divisible by batch_size")

    records: list[dict[str, Any]] = []
    decision_log: list[dict[str, Any]] = []
    agent_acc = defaultdict(lambda: {
        "decisions": 0, "simulations": 0, "regret_sum": 0.0,
        "crr_sum": 0.0, "think_index_sum": 0.0, "raw_index_sum": 0.0,
        "fallbacks": 0, "deadline_misses": 0,
    })
    for n_agents in ns:
        for seed_idx in range(n_seeds):
            # SeedSequence.spawn hierarchy: experiment → N regime → scenario →
            # agent/episode streams and independent per-decision allocator streams.
            scenario_sequence = _scenario_sequence(
                seed_base, full_regimes, n_agents, seed_idx + seed_offset,
            )
            scenario_seed = _seed_value(scenario_sequence)
            policies = _policies(n_agents, library)
            for method in METHODS:
                # Recreate the same child hierarchy for each method so paired
                # methods receive common random-number streams.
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
                total_reward = 0.0
                total_regret = 0.0
                regret_decisions = 0
                total_sims = 0
                total_deadline_misses = 0
                fairness_values: list[float] = []
                active_agent_counts: list[int] = []
                environment_idle_ticks = 0
                episode_resets = 0
                wallclock_seconds = 0.0
                call_latencies: list[float] = []
                for decision_epoch in range(ticks):
                    environment_idle_ticks += _advance_to_ready(env, n_agents)
                    requests = _requests(env)
                    if not requests:
                        raise RuntimeError("ready-agent scheduler failed to produce a request")
                    tick_budget = budget_per_agent * n_agents
                    state_snapshots = {
                        r.agent_id: {
                            "boss_hp": env.duels[r.agent_id].state.boss_hp,
                            "player_hp": env.duels[r.agent_id].state.player_hp,
                            "distance": env.duels[r.agent_id].state.distance,
                            "cooldown": env.duels[r.agent_id].state.cooldown,
                            "windup": env.duels[r.agent_id].state.windup,
                            "phase": env.duels[r.agent_id].state.phase,
                            "tick": env.duels[r.agent_id].state.tick,
                        }
                        for r in requests
                    }
                    method_seed = _seed_value(epoch_seed_sequence.spawn(1)[0])
                    method_started = perf_counter()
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
                            requests, tick_budget, strategy=method,
                            batch_size=batch_size,
                            seed=method_seed,
                            n_models=n_models, mc_samples=mc_samples,
                            kg_estimator=str(config.get("kg_estimator", "mc")),
                        )
                    method_elapsed = perf_counter() - method_started
                    wallclock_seconds += method_elapsed
                    call_latencies.append(method_elapsed)
                    if result.spent != tick_budget:
                        raise AssertionError(
                            f"{method} spent {result.spent}, expected exact budget {tick_budget}"
                        )
                    decisions = {a.agent_id: a.action for a in result.allocations}
                    regret_by_agent = _decision_regrets(env, decisions)
                    tick_regret = sum(x["regret"] for x in regret_by_agent.values())
                    n_decisions = len(regret_by_agent)
                    total_regret += tick_regret
                    regret_decisions += n_decisions
                    total_sims += result.spent
                    total_deadline_misses += result.deadline_misses
                    by_id = {a.agent_id: a.simulations for a in result.allocations}
                    active_ids = [r.agent_id for r in requests]
                    fairness_values.append(_jain([by_id.get(i, 0) for i in active_ids]))
                    active_agent_counts.append(len(active_ids))
                    events = env.tick(decisions, served_limit=n_agents)
                    total_reward += sum(event.reward for event in events)
                    event_by_id = {event.agent_id: event for event in events}
                    allocation_by_id = {a.agent_id: a for a in result.allocations}
                    for agent_id, allocation in allocation_by_id.items():
                        event = event_by_id[agent_id]
                        acc = agent_acc[(n_agents, method, agent_id)]
                        acc["decisions"] += 1
                        acc["simulations"] += allocation.simulations
                        acc["regret_sum"] += regret_by_agent[agent_id]["regret"]
                        acc["crr_sum"] += allocation.crr
                        acc["think_index_sum"] += allocation.think_index
                        acc["raw_index_sum"] += allocation.raw_think_index
                        acc["fallbacks"] += int(allocation.fallback != "none")
                        acc["deadline_misses"] += int(allocation.deadline_miss or event.deadline_miss)
                        if include_decision_log:
                            decision_log.append({
                                "schema_version": 2,
                                "experiment_id": "P5_global_allocator_sustained_dev",
                                "regime_id": f"N{n_agents}",
                                "N": n_agents,
                                "seed": scenario_seed,
                                "method": method,
                                "agent_id": agent_id,
                                "decision_epoch": decision_epoch,
                                "tick": decision_epoch,
                                "environment_tick": env.tick_index - 1,
                                "state_summary": state_snapshots[agent_id],
                                "q_estimates": list(allocation.q_estimates),
                                "evpi": allocation.evpi,
                                "raw_evpi": allocation.raw_evpi,
                                "crr_status": allocation.crr_status,
                                "computational_regret": allocation.computational_regret,
                                "crr": allocation.crr,
                                "raw_think_index": allocation.raw_think_index,
                                "think_index": allocation.think_index,
                                "simulations_used": allocation.simulations,
                                "batches": allocation.batches,
                                "route": allocation.route,
                                "route_reason": allocation.reason,
                                "reason": allocation.reason,
                                "chosen_action": allocation.action,
                                "oracle_action": regret_by_agent[agent_id]["oracle_action"],
                                "true_q": regret_by_agent[agent_id]["true_q"],
                                "decision_regret": regret_by_agent[agent_id]["regret"],
                                "executed_action": event.action,
                                "allocation_call_latency_seconds": method_elapsed,
                                "deadline_status": "miss" if allocation.deadline_miss or event.deadline_miss else "met",
                                "fallback": allocation.fallback,
                            })
                    episode_resets += _reset_terminal_duels(
                        env, policies, episode_counts, agent_seed_sequences,
                    )
                records.append({
                    "N": n_agents, "seed": scenario_seed, "method": method,
                    "decision_epochs": ticks,
                    "active_agent_decisions": regret_decisions,
                    "mean_active_agents_per_epoch": float(np.mean(active_agent_counts)),
                    "environment_idle_ticks": environment_idle_ticks,
                    "episode_resets": episode_resets,
                    "total_simulations": total_sims,
                    "expected_total_simulations": tick_budget * ticks,
                    "exact_simulation_budget": total_sims == tick_budget * ticks,
                    "deadline_misses": total_deadline_misses,
                    "mean_decision_regret": float(total_regret / max(1, regret_decisions)),
                    "total_decision_regret": float(total_regret),
                    "mean_jain_simulation_fairness": float(np.mean(fairness_values)) if fairness_values else 0.0,
                    "total_reward": float(total_reward),
                    "wallclock_seconds": float(wallclock_seconds),
                    "allocation_call_latency_mean_seconds": float(np.mean(call_latencies)),
                    "allocation_call_latency_median_seconds": float(np.median(call_latencies)),
                    "allocation_call_latency_p95_seconds": float(np.quantile(call_latencies, 0.95)),
                    "allocation_call_latency_p99_seconds": float(np.quantile(call_latencies, 0.99)),
                })

    agent_diagnostics = []
    for (n_agents, method, agent_id), acc in sorted(agent_acc.items()):
        d = max(1, int(acc["decisions"]))
        agent_diagnostics.append({
            "N": n_agents, "method": method, "agent_id": agent_id,
            "decisions": int(acc["decisions"]),
            "mean_simulations_per_decision": float(acc["simulations"] / d),
            "mean_regret": float(acc["regret_sum"] / d),
            "mean_crr": float(acc["crr_sum"] / d),
            "mean_discounted_think_index": float(acc["think_index_sum"] / d),
            "mean_raw_think_index": float(acc["raw_index_sum"] / d),
            "fallbacks": int(acc["fallbacks"]),
            "deadline_misses": int(acc["deadline_misses"]),
        })

    summaries, paired_comparisons, precision = summarize_records(records, ns, seed_base)

    package_versions = {}
    for package in ("numpy", "scipy", "PyYAML", "pytest"):
        try:
            package_versions[package] = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            package_versions[package] = "not-installed"
    package_root = Path(__file__).resolve().parents[1]
    source_files = {
        "allocator.py": package_root / "planners" / "allocator.py",
        "triage_policy.py": package_root / "planners" / "triage_policy.py",
        "arena_n.py": package_root / "envs" / "arena_n.py",
        "run_phase5_allocator_validation.py": Path(__file__).resolve(),
    }
    metadata = {
        "commit_hash": os.environ.get("AETHER_GIT_COMMIT") or "UNAVAILABLE_NO_GIT_METADATA_IN_ARCHIVE",
        "package_version": package_version,
        "algorithm_revision": "P5_dynamic_CRR_exact_budget_seedsequence_v1",
        "source_sha256": {
            name: hashlib.sha256(path.read_bytes()).hexdigest()
            for name, path in source_files.items()
        },
        "seed_generation": "numpy SeedSequence.spawn hierarchy: experiment -> N regime -> scenario -> agent/episode and decision-epoch allocator streams",
        "python_version": platform.python_version(),
        "platform": platform.platform(),
        "cpu_model_or_architecture": platform.processor() or platform.machine(),
        "logical_cpu_count": os.cpu_count(),
        "package_versions": package_versions,
        "config_sha256": hashlib.sha256(config_path_obj.read_bytes()).hexdigest(),
        "scenario_seeds": sorted({int(r["seed"]) for r in records}),
        "timing_method": "time.perf_counter around allocator call only",
        "seed_role": seed_role,
        "test_seeds_used": seed_role == "confirmatory_test",
    }
    return {
        "metadata": metadata,
        "phase": "P5 global shared-budget allocator sustained validation",
        "project": "AETHER",
        "framework": "TRIAGE",
        "seed_role": seed_role,
        "config": config,
        "methods": list(METHODS),
        "summaries_by_N": summaries,
        "paired_comparisons_by_N": paired_comparisons,
        "precision_by_N": precision,
        "records": records,
        "agent_diagnostics": agent_diagnostics,
        "decision_log": decision_log,
        "interpretation": (
            "Sustained development experiment only. Every method receives the same "
            "fixed total simulation budget per decision epoch. Seed role is taken "
            "from the frozen config. Equal-wall-clock is a separate experiment."
        ),
    }


def write_outputs(result: dict[str, Any], output_dir: str = "results/phase5") -> None:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    logs = result.get("decision_log", [])
    summary = {k: v for k, v in result.items() if k != "decision_log"}
    (out / "P5_ALLOCATOR_SUSTAINED_RESULTS.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8",
    )
    with gzip.open(out / "P5_ALLOCATOR_SUSTAINED_DECISION_LOG.jsonl.gz",
                   "wt", encoding="utf-8") as f:
        for item in logs:
            f.write(json.dumps(item, separators=(",", ":")) + "\\n")


if __name__ == "__main__":
    result = run(include_decision_log=False)
    write_outputs(result)
    print(json.dumps({k: v for k, v in result.items()
                      if k not in ("records", "decision_log")}, indent=2))
