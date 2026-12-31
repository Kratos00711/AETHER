"""Small-N development-only smoke matrix for the v7.82 runner."""
from __future__ import annotations
import json
from pathlib import Path
from aether_v6.bayes_rl_fdm_benchmarks_v779 import benchmark_pair
from aether_v6.bayes_rl_fdm_protocol_v780 import FDMDevelopmentProtocol
from aether_v6.bayes_rl_fdm_protocol_v782 import run_fdm_paired_development


def main():
    agents = {
        "beb_kn": {"beta": 0.5},
        "sboss_v781": {"epsilon": 0.5, "delta": 1.0, "max_samples_per_row": 20},
        "sboss_v782": {"epsilon": 0.5, "delta": 1.0, "max_samples_per_row": 20},
        "bfs3": {"K": 2, "C": 2, "depth": 2, "max_fsss_nodes": 100},
    }
    protocol = FDMDevelopmentProtocol(n_mdps=2, horizon=8, gamma=0.95,
                                      mdp_seed_base=61000, trajectory_seed_base=93000)
    suites = []
    for task in ("gc", "gdl", "grid"):
        for prior_case in ("accurate", "inaccurate"):
            prior, test = benchmark_pair(task, prior_case)
            suite = run_fdm_paired_development(prior, test, agents, protocol)
            suites.append({"task": task, "prior_case": prior_case, "suite": suite})
    payload = {
        "schema": "aether.fdm.parallel_smoke.v782",
        "status": "DEVELOPMENT_ONLY_NOT_CONFIRMATORY",
        "suite_count": len(suites),
        "trajectory_run_count": sum(len(item["suite"]["runs"][name]["episodes"])
                                     for item in suites for name in agents),
        "tasks": ["gc", "gdl", "grid"],
        "prior_cases": ["accurate", "inaccurate"],
        "agents": list(agents),
        "protocol": {"n_mdps": protocol.n_mdps, "horizon": protocol.horizon, "gamma": protocol.gamma},
        "pairing_verified": True,
        "suites": suites,
        "limitations": ["small-N development smoke only", "no author C++ parity", "offline training remains unimplemented"],
    }
    out = Path(__file__).resolve().parents[1] / "results" / "dev" / "fdm_parallel_smoke_v782.json"
    out.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({k: payload[k] for k in ("status", "suite_count", "trajectory_run_count", "pairing_verified")}, indent=2))


if __name__ == "__main__":
    main()
