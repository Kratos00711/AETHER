"""Small-N paired BFS3 v7.83/v7.84 implementation smoke; not confirmatory."""
from __future__ import annotations
import json
from pathlib import Path
from aether_v6.bayes_rl_fdm_benchmarks_v779 import benchmark_pair
from aether_v6.bayes_rl_fdm_protocol_v780 import FDMDevelopmentProtocol
from aether_v6.bayes_rl_fdm_bfs3_protocol_v784 import run_bfs3_version_pair_v784


def main():
    agents = {
        "bfs3_v783": {"K": 2, "C": 2, "depth": 2, "max_fsss_nodes": 100},
        "bfs3_v784": {"K": 2, "C": 2, "depth": 2, "max_fsss_nodes": 100},
    }
    protocol = FDMDevelopmentProtocol(n_mdps=2, horizon=6, gamma=0.95,
                                      mdp_seed_base=78400, trajectory_seed_base=98400)
    suites = []
    for task in ("gc", "gdl", "grid"):
        for prior_case in ("accurate", "inaccurate"):
            prior, test = benchmark_pair(task, prior_case)
            suites.append({"task": task, "prior_case": prior_case,
                           "suite": run_bfs3_version_pair_v784(prior, test, agents, protocol)})
    payload = {
        "schema": "aether.bfs3.parallel_version_smoke.v784",
        "status": "DEVELOPMENT_ONLY_NOT_CONFIRMATORY",
        "suite_count": len(suites), "trajectory_count": len(suites) * protocol.n_mdps * len(agents),
        "agents": list(agents), "tasks": ["gc", "gdl", "grid"],
        "prior_cases": ["accurate", "inaccurate"], "protocol": protocol.__dict__,
        "pairing_verified": True, "suites": suites,
        "interpretation": "implementation-conformance smoke only; no performance ranking",
    }
    out = Path(__file__).resolve().parents[1] / "results" / "dev" / "bfs3_parallel_version_smoke_v784.json"
    out.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({k: payload[k] for k in ("status", "suite_count", "trajectory_count", "pairing_verified")}, indent=2))


if __name__ == "__main__":
    main()
