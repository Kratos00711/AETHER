#!/usr/bin/env python3
"""Inventory seed-related arithmetic and XOR in active Python source.

Static candidate inventory only: formulas and source hashes do not establish
runtime reachability, seed ownership, or effective-stream disjointness.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import re
from pathlib import Path

SEED_NAME = re.compile(r"(?:^|_)(?:seed|seeds|random_state|random_seed|rng_state)(?:$|_)", re.I)
SEED_COLLECTION_NAME = re.compile(
    r"(?:^|_)(?:seeds|seed_set|seed_values|seed_list|seed_manifest|seed_sequences|seed_batches)(?:$|_)", re.I)
SEED_META_NAME = re.compile(r"(?:calls|keywords|names|regex|pattern|fields)$", re.I)
SEED_KEYWORD = re.compile(r"(?:seed|random_state|random_seed|rng_state)", re.I)
TRANSFORM_OPS = (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.FloorDiv, ast.Mod,
                 ast.Pow, ast.BitXor, ast.BitOr, ast.BitAnd, ast.LShift, ast.RShift)


def _is_seed_name(name: str) -> bool:
    return (bool(SEED_NAME.search(name))
            and not bool(SEED_COLLECTION_NAME.search(name))
            and not bool(SEED_META_NAME.search(name)))


def _contains_seed(node: ast.AST) -> bool:
    return any(isinstance(child, ast.Name) and _is_seed_name(child.id)
               for child in ast.walk(node))


def _contains_text_constant(node: ast.AST) -> bool:
    return any(isinstance(child, ast.Constant) and isinstance(child.value, str)
               for child in ast.walk(node))


def _target_names(node: ast.AST) -> list[str]:
    return [child.id for child in ast.walk(node) if isinstance(child, ast.Name)]


def _context(node: ast.AST, parents: dict[ast.AST, ast.AST]) -> str:
    child = node
    parent = parents.get(child)
    for _ in range(8):
        if parent is None:
            break
        if isinstance(parent, ast.Call):
            for kw in parent.keywords:
                if kw.value is child or node in ast.walk(kw.value):
                    if kw.arg and SEED_KEYWORD.search(kw.arg):
                        return f"keyword_handoff:{kw.arg}"
        if isinstance(parent, (ast.Assign, ast.AnnAssign, ast.NamedExpr)):
            value = getattr(parent, "value", None)
            if value is child or (value is not None and node in ast.walk(value)):
                targets = getattr(parent, "targets", None)
                target_names = [name for target in (targets or []) for name in _target_names(target)]
                target = getattr(parent, "target", None)
                if target is not None:
                    target_names.extend(_target_names(target))
                matching = [name for name in target_names if _is_seed_name(name)]
                if matching:
                    return "seed_variable_assignment:" + ",".join(sorted(set(matching)))
                return "other_assignment"
        child, parent = parent, parents.get(parent)
    return "other_seed_related_arithmetic"


def inspect_file(path: Path, root: Path) -> dict:
    rel = path.relative_to(root).as_posix()
    try:
        source = path.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=rel)
    except (OSError, UnicodeError, SyntaxError) as exc:
        return {"path": rel, "parse_error": f"{type(exc).__name__}: {exc}"}
    parents = {child: node for node in ast.walk(tree) for child in ast.iter_child_nodes(node)}
    candidates = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.BinOp) or not isinstance(node.op, TRANSFORM_OPS):
            continue
        if not _contains_seed(node) or _contains_text_constant(node):
            continue
        parent = parents.get(node)
        if isinstance(parent, ast.BinOp) and isinstance(parent.op, TRANSFORM_OPS) and _contains_seed(parent):
            continue
        operators = sorted({type(child.op).__name__ for child in ast.walk(node)
                            if isinstance(child, ast.BinOp) and isinstance(child.op, TRANSFORM_OPS)})
        identifiers = sorted({child.id for child in ast.walk(node)
                              if isinstance(child, ast.Name) and _is_seed_name(child.id)})
        candidates.append({
            "line": node.lineno,
            "column": node.col_offset,
            "expression": ast.get_source_segment(source, node) or ast.unparse(node),
            "normalized_expression": ast.unparse(node),
            "operators": operators,
            "transform_family": "xor" if operators == ["BitXor"] else
                                "mixed" if "BitXor" in operators else "arithmetic_or_bitwise",
            "seed_identifiers": identifiers,
            "context": _context(node, parents),
            "classification": "static_transform_candidate_not_lineage_or_disjointness_proof",
        })
    candidates.sort(key=lambda row: (row["line"], row["column"], row["normalized_expression"]))
    return {
        "path": rel,
        "file_sha256": hashlib.sha256(source.encode("utf-8")).hexdigest(),
        "transform_candidate_count": len(candidates),
        "transform_candidates": candidates,
    }


def build(root: Path, paths: list[str]) -> dict:
    files = []
    for rel in paths:
        path = root / rel
        if path.is_dir():
            files.extend(path.rglob("*.py"))
        elif path.is_file() and path.suffix == ".py":
            files.append(path)
    rows = [inspect_file(path, root) for path in sorted(set(files))]
    parse_errors = [row for row in rows if "parse_error" in row]
    transformed = [row for row in rows if row.get("transform_candidate_count", 0)]
    candidates = [item for row in transformed for item in row["transform_candidates"]]
    return {
        "schema": "aether.active-seed-transform-inventory.v946",
        "classification": "static_source_transform_candidates_not_runtime_lineage_or_disjointness",
        "scope": paths,
        "python_files_scanned": len(rows),
        "files_with_transform_candidates": len(transformed),
        "transform_candidate_count": len(candidates),
        "transform_family_counts": {
            family: sum(item["transform_family"] == family for item in candidates)
            for family in ("arithmetic_or_bitwise", "xor", "mixed")
        },
        "parse_errors": parse_errors,
        "files": rows,
        "limitations": [
            "AST expressions do not prove runtime reachability or that the expression is used as a seed.",
            "Dynamic transformations, positional seed flow, native code and notebooks may be missed.",
            "Different expressions may produce equal values; this inventory computes no collisions or disjointness.",
            "Historical ownership and authorization status require source/result/manifest review.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".")
    parser.add_argument("--paths", nargs="+", default=["src/aether_v6", "experiments", "tools"])
    parser.add_argument("--output", default="diagnostics/current_seed_transform_inventory_v946.json")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    report = build(root, args.paths)
    output = root / args.output
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in (
        "python_files_scanned", "files_with_transform_candidates",
        "transform_candidate_count", "transform_family_counts")}, sort_keys=True))
    return 1 if report["parse_errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
