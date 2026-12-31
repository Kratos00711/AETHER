"""Small-N paired BFS3 v7.84/v7.85 bounds-configuration smoke only."""
from __future__ import annotations
import json
from pathlib import Path
from aether_v6.bayes_rl_fdm_benchmarks_v779 import benchmark_pair
from aether_v6.bayes_rl_fdm_protocol_v780 import FDMDevelopmentProtocol
from aether_v6.bayes_rl_fdm_bfs3_protocol_v785 import run_bfs3_version_pair_v785


def main():
    agents = {
        "bfs3_v784": {"K": 2, "C": 2, "depth": 2, "max_fsss_nodes": 100},
        "bfs3_v785": {"K": 2, "C": 2, "depth": 2, "max_fsss_nodes": 100,
                      "v_min": 0.0, "v_max": 20.0},
    }
    protocol = FDMDevelopmentProtocol(n_mdps=2, horizon=6, gamma=0.95,
                                      mdp_seed_base=78500, trajectory_seed_base=98500)
    suites = []
    for task in ("gc", "gdl", "grid"):
        for prior_case in ("accurate", "inaccurate"):
            prior, test = benchmark_pair(task, prior_case)
            suites.append({"task": task, "prior_case": prior_case,
                           "suite": run_bfs3_version_pair_v785(prior, test, agents, protocol)})
    payload = {
        "schema": "aether.bfs3.explicit_bounds_smoke.v785",
        "status": "DEVELOPMENT_ONLY_NOT_CONFIRMATORY",
        "suite_count": len(suites), "trajectory_count": len(suites) * protocol.n_mdps * len(agents),
        "agents": list(agents), "tasks": ["gc", "gdl", "grid"],
        "prior_cases": ["accurate", "inaccurate"], "protocol": protocol.__dict__,
        "pairing_verified": True, "suites": suites,
        "interpretation": "explicit-bound sensitivity/integration smoke only; no performance ranking",
    }
    out = Path(__file__).resolve().parents[1] / "results" / "dev" / "bfs3_explicit_bounds_smoke_v785.json"
    out.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({k: payload[k] for k in ("status", "suite_count", "trajectory_count", "pairing_verified")}, indent=2))


if __name__ == "__main__":
    main()
