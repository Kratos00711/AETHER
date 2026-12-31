#!/usr/bin/env python3
"""Cross-check selected Track B v4 manuscript headline claims against frozen result JSON.

This is a consistency audit, not an independent reproduction of the experiment.
Run from the execution directory or pass --execution-dir.
"""
from __future__ import annotations
import argparse, json
from pathlib import Path

def close(a, b, tol=1e-10):
    return abs(float(a) - float(b)) <= tol

def audit(execution_dir: Path) -> list[str]:
    results = execution_dir / "results"
    summary = json.loads((results / "confirmatory_summary_v4.json").read_text())
    analysis = json.loads((results / "confirmatory_analysis_v4.json").read_text())
    errors = []
    oc = summary["overall_confirmatory"]
    for key in ("G1_pass", "G2_pass", "G3_pass", "G5_primary_family_pass",
                "H2_pass", "H3_pass", "H4_pass", "all_confirmatory_primary_hypotheses_pass"):
        if oc.get(key) is not True:
            errors.append(f"overall_confirmatory.{key} is not true")
    if summary["ledger"]["consumed_count"] != 356:
        errors.append("consumed_count != 356")
    if summary["ledger"]["reserve_roots_used"] != 0:
        errors.append("reserve_roots_used != 0")
    if summary["ledger"]["status_counts"].get("unused") != 39:
        errors.append("unused reserve count != 39")

    checks = [
        ("G1 mean gain", analysis["G1"]["comparisons"]["gain_vs_b1"]["bootstrap"]["mean"], 0.2252),
        ("G1 CI lower", analysis["G1"]["comparisons"]["gain_vs_b1"]["bootstrap"]["ci95_lower"], 0.1652),
        ("G1 CI upper", analysis["G1"]["comparisons"]["gain_vs_b1"]["bootstrap"]["ci95_upper"], 0.2852),
        ("G3 oracle gap", analysis["G3"]["oracle_minus_equal"]["bootstrap"]["mean"], 0.09808921130952379),
        ("H2 mean difference", analysis["G5"]["H2"]["bootstrap"]["mean"], 0.02896562499999998),
        ("H2 mean adaptive queries", summary["G5"]["H2"]["mean_adaptive_queries"], 2.03125),
        ("H3 mean difference", analysis["G5"]["H3"]["bootstrap"]["mean"], 0.11791086309523807),
        ("H4 p95 latency", summary["G5"]["H4"]["dynamic_runtime"]["p95_ms"], 0.045167),
    ]
    for label, actual, expected in checks:
        if not close(actual, expected):
            errors.append(f"{label}: expected {expected}, found {actual}")
    if analysis["G5"]["H4"]["same_registered_outcome_estimand_as_H3"] is not True:
        errors.append("H4/H3 shared outcome estimand qualification missing")
    return errors

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--execution-dir", type=Path, default=Path("."))
    args = p.parse_args()
    errors = audit(args.execution_dir)
    if errors:
        print("FAIL")
        for e in errors: print("-", e)
        raise SystemExit(1)
    print("PASS: 8 headline numerical anchors, gate flags, and seed-ledger counts match frozen JSON.")
    print("Scope: manuscript/result consistency only; not independent experimental reproduction.")

if __name__ == "__main__":
    main()
