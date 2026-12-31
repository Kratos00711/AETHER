"""Reproducible cProfile and wall-time benchmark for the P5 global allocator."""
from __future__ import annotations

import cProfile
import io
import json
import platform
import pstats
import statistics
import time
from pathlib import Path

from triage.envs.arena_n import ArenaN, legal_boss_actions
from triage.planners.allocator import AgentRequest, allocate_global


def benchmark(n_agents: int, repeats: int = 5) -> dict:
    env = ArenaN(["aggressive"] * n_agents, seed=731, deadline_budget=n_agents)
    requests = [
        AgentRequest(
            i, env.models[i], legal_boss_actions(env.duels[i].state),
            urgency=float(10 - env.duels[i].state.player_hp),
            deadline=1, cached_action=env.cached_actions[i], tick=0,
        )
        for i in env.ready_agents()
    ]
    times = []
    result = None
    for repeat in range(repeats):
        started = time.perf_counter()
        result = allocate_global(
            requests, 8 * n_agents, batch_size=4, min_batches=1,
            mode="budget_constrained", seed=9001 + repeat,
            n_models=256, mc_samples=32,
        )
        times.append(time.perf_counter() - started)
    profiler = cProfile.Profile()
    profiler.enable()
    result = allocate_global(
        requests, 8 * n_agents, batch_size=4, min_batches=1,
        mode="budget_constrained", seed=9001,
        n_models=256, mc_samples=32,
    )
    profiler.disable()
    stream = io.StringIO()
    pstats.Stats(profiler, stream=stream).sort_stats("cumtime").print_stats(12)
    return {
        "N": n_agents,
        "repeats": repeats,
        "median_seconds": statistics.median(times),
        "mean_seconds": statistics.mean(times),
        "min_seconds": min(times),
        "max_seconds": max(times),
        "simulations_spent": result.spent,
        "budget": result.tick_budget,
        "heap_pops": result.heap_pops,
        "profile_top12": stream.getvalue(),
    }


if __name__ == "__main__":
    report = {
        "python": platform.python_version(),
        "platform": platform.platform(),
        "results": [benchmark(n) for n in (64, 256)],
    }
    out = Path("results/phase5/P5_ALLOCATOR_PROFILE.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
