#!/usr/bin/env python3
"""Static experiment-launcher and seed-boundary audit (v7.28).

This inventory is deliberately conservative. It reports source-level signals
and cannot prove runtime reachability, preregistration compliance, or absence
of dynamically constructed launch paths.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
from pathlib import Path

SEED_CALLS = {
    "default_rng", "randomstate", "seedsequence", "seed", "randint",
    "integers", "permutation", "choice", "shuffle", "manual_seed",
    "generator", "random",
}
LAUNCH_CALLS = {
    "run_isolated_family_adapter", "run_spawn_isolated_adapter",
    "run_isolated_comparator", "run_comparator_pipeline",
    "run_bmps_full_pipeline", "run_bandit_comparator_episode",
    "run_voc_comparator_episode", "run_bamcp_search_pipeline",
    "run_uct_search_pipeline", "run_exact_dp_decision_pipeline",
    "run_dqn_lifecycle_pipeline", "run_bmps_multi_paper_protocol",
    "run_bandit_episode", "run_voc_pilot",
}
GUARD_CALLS = {
    "preflight_entrypoint", "preflight_development_execution",
    "audit_contract_record", "audit_contract_panel",
    "run_isolated_family_adapter",
}
CONTRACT_NAMES = {
    "evaluation_contract", "contract_sha256", "test_seed_manifest_sha256",
    "evaluation_world_manifest_sha256", "test_seed_block",
}
SEED_HANDOFF_KEYWORDS = {"seed", "seed_value", "random_state", "rng", "generator"}


def inspect(path: Path, root: Path) -> dict:
    # Keep source classification platform-independent.  On Windows, str(Path)
    # uses backslashes and would silently classify every experiment file as a
    # non-experiment when checked against the POSIX prefix below.
    rel = path.relative_to(root).as_posix()
    try:
        source = path.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=rel)
    except (OSError, UnicodeError, SyntaxError) as exc:
        return {"path": rel, "parse_error": f"{type(exc).__name__}: {exc}"}
    calls, names, imports = set(), set(), set()
    main_guard_calls = set()
    has_main_guard = False
    rng_api_call_sites = []
    seed_handoff_call_sites = []
    seed_transform_call_sites = []

    def call_name(fn: ast.expr) -> str:
        return (fn.id if isinstance(fn, ast.Name) else
                fn.attr if isinstance(fn, ast.Attribute) else "").lower()

    def is_main_guard(test: ast.expr) -> bool:
        for node in ast.walk(test):
            if not isinstance(node, ast.Compare):
                continue
            left_name = isinstance(node.left, ast.Name) and node.left.id == "__name__"
            right_main = any(isinstance(value, ast.Constant) and value.value == "__main__"
                             for value in node.comparators)
            left_main = isinstance(node.left, ast.Constant) and node.left.value == "__main__"
            right_name = any(isinstance(value, ast.Name) and value.id == "__name__"
                             for value in node.comparators)
            if (left_name and right_main) or (left_main and right_name):
                return True
        return False

    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            fn = node.func
            call = call_name(fn)
            calls.add(call)
            if call in SEED_CALLS:
                rng_api_call_sites.append({
                    "line": node.lineno,
                    "column": node.col_offset,
                    "call": call,
                    "source": ast.get_source_segment(source, node),
                })
            handoff_keywords = sorted(
                keyword.arg.lower() for keyword in node.keywords
                if keyword.arg and keyword.arg.lower() in SEED_HANDOFF_KEYWORDS
            )
            if handoff_keywords:
                seed_handoff_call_sites.append({
                    "line": node.lineno,
                    "column": node.col_offset,
                    "call": ast.get_source_segment(source, node.func),
                    "keywords": handoff_keywords,
                    "source": ast.get_source_segment(source, node),
                })
        elif isinstance(node, ast.If) and is_main_guard(node.test):
            has_main_guard = True
            for child in node.body:
                for nested in ast.walk(child):
                    if isinstance(nested, ast.Call):
                        main_guard_calls.add(call_name(nested.func))
        elif isinstance(node, ast.Name):
            names.add(node.id.lower())
        elif isinstance(node, ast.Attribute):
            names.add(node.attr.lower())
        elif isinstance(node, ast.keyword) and node.arg:
            names.add(node.arg.lower())
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            for alias in node.names:
                imports.add(alias.name.lower())
        if isinstance(node, ast.BinOp):
            segment = ast.get_source_segment(source, node)
            names_in_expr = [n.id for n in ast.walk(node) if isinstance(n, ast.Name)]
            if segment and any("seed" in name.lower() for name in names_in_expr):
                seed_transform_call_sites.append({
                    "line": node.lineno,
                    "column": node.col_offset,
                    "expression": segment,
                    "operator": type(node.op).__name__,
                })
    seed_calls = sorted(calls & SEED_CALLS)
    launches = sorted(calls & LAUNCH_CALLS)
    guard_calls = sorted(calls & GUARD_CALLS)
    contract_signals = sorted(x for x in CONTRACT_NAMES if x in names)
    candidate = bool(seed_calls or seed_handoff_call_sites or launches or contract_signals or "__main__" in names)
    is_experiment = rel.startswith("experiments/")
    unguarded_launch = bool(is_experiment and launches and not guard_calls and not contract_signals)
    unbound_seed_entrypoint = bool(
        is_experiment and (seed_calls or seed_handoff_call_sites) and has_main_guard
        and not guard_calls and not contract_signals
    )
    return {
        "path": rel,
        "file_sha256": hashlib.sha256(source.encode("utf-8")).hexdigest(),
        "candidate": candidate,
        "experiment_source": is_experiment,
        "seed_generation_calls": seed_calls,
        "rng_api_call_sites": sorted(rng_api_call_sites, key=lambda x: (x["line"], x["column"])),
        "seed_handoff_call_sites": sorted(seed_handoff_call_sites, key=lambda x: (x["line"], x["column"])),
        "seed_transform_call_sites": sorted(
            seed_transform_call_sites, key=lambda x: (x["line"], x["column"])
        ),
        "direct_launch_calls": launches,
        "preflight_or_audit_calls": guard_calls,
        "contract_or_manifest_signals": contract_signals,
        "static_unguarded_launch_candidate": unguarded_launch,
        "has_main_guard": has_main_guard,
        "main_guard_calls": sorted(main_guard_calls),
        "seed_bearing_main_guard_without_manifest_signal": unbound_seed_entrypoint,
        "imports": sorted(imports),
    }


def build(root: Path, paths: list[str]) -> dict:
    files = []
    for rel in paths:
        base = root / rel
        if base.is_dir():
            files.extend(base.rglob("*.py"))
        elif base.is_file() and base.suffix == ".py":
            files.append(base)
    rows = [inspect(p, root) for p in sorted(set(files))]
    experiments = [r for r in rows if r.get("experiment_source")]
    return {
        "schema": "aether.launcher-seed-audit.v728",
        "scope": paths,
        "python_files_scanned": len(rows),
        "parse_errors": [r for r in rows if "parse_error" in r],
        "candidate_files": [r for r in rows if r.get("candidate")],
        "experiment_files_scanned": len(experiments),
        "experiment_seed_generators": [r for r in experiments if r["seed_generation_calls"]],
        "experiment_seed_handoffs": [r for r in experiments if r["seed_handoff_call_sites"]],
        "experiment_direct_launches": [r for r in experiments if r["direct_launch_calls"]],
        "static_unguarded_launch_candidates": [
            r for r in experiments if r["static_unguarded_launch_candidate"]
        ],
        "seed_bearing_main_guard_without_manifest_signal": [
            r for r in experiments if r["seed_bearing_main_guard_without_manifest_signal"]
        ],
        "limitations": [
            "Static AST signals do not prove runtime reachability or actual seed consumption.",
            "Dynamic imports, reflection, generated commands, notebooks, shell scripts, and external launchers may be missed.",
            "A static unguarded candidate is a review target, not proof of a policy violation.",
            "This inventory does not classify any run as confirmatory or authorize seed allocation.",
        ],
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--paths", nargs="+", default=["experiments", "tools", "src/aether_v6"])
    ap.add_argument("--output", default="diagnostics/launcher_seed_audit_v728.json")
    ns = ap.parse_args()
    root = Path(ns.root).resolve()
    result = build(root, ns.paths)
    out = root / ns.output
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "python_files_scanned": result["python_files_scanned"],
        "experiment_files_scanned": result["experiment_files_scanned"],
        "seed_generators": len(result["experiment_seed_generators"]),
        "direct_launches": len(result["experiment_direct_launches"]),
        "static_unguarded_launch_candidates": len(result["static_unguarded_launch_candidates"]),
        "parse_errors": len(result["parse_errors"]),
        "output": str(out),
    }))
    return 1 if result["parse_errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
