#!/usr/bin/env python3
"""Conservative static inventory of potential experiment launch/seed code (v7.24).

This is a discovery aid only. It does not prove that a path is confirmatory,
that all launch paths are found, or that a seed is preregistered.
"""
from __future__ import annotations
import argparse, ast, json
from pathlib import Path

SEED_TERMS = ("seed", "rng", "random_state", "preregister", "confirmatory", "experiment", "replicate")
CLI_TERMS = ("ArgumentParser", "add_argument", "__main__")


def inspect_file(path: Path, root: Path) -> dict:
    try:
        source = path.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=str(path))
    except (OSError, UnicodeError, SyntaxError) as exc:
        return {"path": str(path.relative_to(root)), "parse_error": f"{type(exc).__name__}: {exc}"}
    names, calls = set(), set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.add(node.name.lower())
        elif isinstance(node, ast.Name):
            names.add(node.id.lower())
        elif isinstance(node, ast.Attribute):
            names.add(node.attr.lower())
        elif isinstance(node, ast.Call):
            fn = node.func
            calls.add((fn.id if isinstance(fn, ast.Name) else fn.attr if isinstance(fn, ast.Attribute) else "").lower())
        elif isinstance(node, ast.keyword) and node.arg:
            names.add(node.arg.lower())
        elif isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value == "__main__":
            names.add("__main__")
    seed_hits = sorted(term for term in SEED_TERMS if any(term in item for item in names | calls))
    cli_hits = sorted(term for term in CLI_TERMS if any(term.lower() in item for item in names | calls))
    return {"path": str(path.relative_to(root)), "seed_or_experiment_signals": seed_hits,
            "cli_signals": cli_hits, "candidate": bool(seed_hits or cli_hits)}


def build_inventory(root: Path, paths: list[str]) -> dict:
    files = []
    for rel in paths:
        base = root / rel
        if base.is_dir():
            files.extend(sorted(base.rglob("*.py")))
        elif base.is_file() and base.suffix == ".py":
            files.append(base)
    unique = sorted(set(files))
    rows = [inspect_file(path, root) for path in unique]
    return {"schema": "aether.launcher-inventory.v724", "scope": paths,
            "python_files_scanned": len(rows), "candidate_files": sum(bool(r.get("candidate")) for r in rows),
            "parse_errors": [r for r in rows if "parse_error" in r],
            "candidates": [r for r in rows if r.get("candidate")],
            "interpretation": "Static discovery only; not proof of confirmatory launcher coverage or preregistration compliance."}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--paths", nargs="+", default=["src/aether_v6", "tools"])
    ap.add_argument("--output", default="diagnostics/launcher_inventory_v724.json")
    ns = ap.parse_args(); root = Path(ns.root).resolve()
    result = build_inventory(root, ns.paths)
    out = root / ns.output; out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"python_files_scanned": result["python_files_scanned"],
                      "candidate_files": result["candidate_files"],
                      "parse_errors": len(result["parse_errors"]), "output": str(out)}))
    return 1 if result["parse_errors"] else 0

if __name__ == "__main__":
    raise SystemExit(main())
