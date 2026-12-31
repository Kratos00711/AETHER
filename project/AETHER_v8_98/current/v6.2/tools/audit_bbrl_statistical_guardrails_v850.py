#!/usr/bin/env python3
"""Run AETHER's BBRL-side statistical guardrails on a JSON record file."""
import argparse, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from aether_v6.bayes_rl_bbrl_statistical_guardrails_v829 import build_guardrail_report

def main():
    p=argparse.ArgumentParser(); p.add_argument("records", type=Path); p.add_argument("--algorithm-a", required=True); p.add_argument("--algorithm-b", required=True); p.add_argument("--expected-mdps", type=Path, required=True, help="JSON file containing an array of MDP IDs"); p.add_argument("--output", type=Path, required=True); p.add_argument("--seed", type=int, default=20261205)
    a=p.parse_args(); rows=json.loads(a.records.read_text()); ids=json.loads(a.expected_mdps.read_text())
    report=build_guardrail_report(rows, algorithm_a=a.algorithm_a, algorithm_b=a.algorithm_b, expected_mdp_ids=ids, seed=a.seed)
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True)+"\n"); print(json.dumps({"admission":report["admission"],"output":str(a.output)}, indent=2))
    return 0 if report["admission"] != "BLOCKED" else 2
if __name__ == "__main__": raise SystemExit(main())
