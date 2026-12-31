#!/usr/bin/env python3
"""Refined source-language audit for RNG-bearing experiment scripts (v7.30).

Separates mentions of confirmatory work from affirmative claims. Source-only:
this does not execute scripts, prove runtime reachability, or authorize runs.
"""
from __future__ import annotations
import argparse, ast, hashlib, json, re
from pathlib import Path

from audit_rng_experiment_sources_v729 import CLASSIFICATIONS

_CONFIRMATORY = re.compile(r"\bconfirmator(?:y|ily)\b", re.IGNORECASE)
_NEGATION = re.compile(r"\b(?:no|not|never|without|does\s+not|do\s+not|cannot|can't|isn't|aren't|non[- ]?)\b", re.IGNORECASE)


def classify_confirmatory_language(docstring: str | None) -> dict[str, object]:
    """Conservative phrase-level classification; ambiguity is never a positive claim."""
    if not docstring:
        return {"status": "not_mentioned", "mentions": [], "affirmative_claim": False}
    mentions = []
    for match in _CONFIRMATORY.finditer(docstring):
        start, end = match.span()
        sentence_start = max(docstring.rfind(".", 0, start), docstring.rfind(";", 0, start)) + 1
        sentence_end_candidates = [p for p in (docstring.find(".", end), docstring.find(";", end)) if p >= 0]
        sentence_end = min(sentence_end_candidates) if sentence_end_candidates else len(docstring)
        sentence = docstring[sentence_start:sentence_end].strip()
        prefix = docstring[sentence_start:start]
        negated = bool(_NEGATION.search(prefix))
        mentions.append({"term": match.group(0), "sentence": sentence, "negated": negated})
    if not mentions:
        status = "not_mentioned"
    elif any(not item["negated"] for item in mentions) and any(item["negated"] for item in mentions):
        status = "mixed_or_ambiguous"
    elif any(not item["negated"] for item in mentions):
        status = "affirmative_language_present"
    else:
        status = "explicitly_not_claimed"
    return {"status": status, "mentions": mentions,
            "affirmative_claim": status == "affirmative_language_present"}


def _call_name(node: ast.AST) -> str:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        parent = _call_name(node.value)
        return f"{parent}.{node.attr}" if parent else node.attr
    return ""


def _source_signals(tree: ast.AST) -> dict[str, object]:
    rng = set()
    process = set()
    dynamic = set()
    file_io = set()
    direct_pipelines = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            name = _call_name(node.func)
            tail = name.split(".")[-1]
            if tail in {"default_rng", "RandomState", "seed", "rand", "randn", "random", "choice",
                        "integers", "permutation", "shuffle", "normal", "beta", "binomial"}:
                rng.add(name)
            if name.startswith(("subprocess.", "multiprocessing.", "concurrent.futures.", "joblib.")) or name in {"os.system", "os.popen"}:
                process.add(name)
            if name in {"eval", "exec", "__import__"} or name.startswith("importlib."):
                dynamic.add(name)
            if tail in {"open", "read_text", "read_bytes", "write_text", "write_bytes", "to_csv", "to_json", "save", "load"}:
                file_io.add(name)
            if tail.startswith("run_") and ("pipeline" in name or "comparator" in name or "sampler" in name):
                direct_pipelines.add(name)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            names = [x.name for x in node.names] if isinstance(node, ast.Import) else [node.module or ""]
            for name in names:
                if name.startswith(("subprocess", "multiprocessing", "concurrent.futures", "joblib")):
                    process.add("import:" + name)
                if name.startswith("importlib"):
                    dynamic.add("import:" + name)
    return {"rng_api_calls": sorted(rng), "process_launch_surfaces": sorted(process),
            "dynamic_execution_or_import_surfaces": sorted(dynamic),
            "file_io_surfaces": sorted(file_io), "pipeline_like_calls": sorted(direct_pipelines)}


def build_report(root: Path) -> dict[str, object]:
    source_inventory = json.loads((root / "diagnostics/launcher_seed_audit_v728.json").read_text())
    rng_items = {item["path"]: item for item in source_inventory["experiment_seed_generators"]}
    entries = []
    for path in sorted((root / "experiments").glob("*.py")):
        rel = path.relative_to(root).as_posix()
        raw = path.read_bytes()
        text = raw.decode("utf-8")
        tree = ast.parse(text)
        doc_language = classify_confirmatory_language(ast.get_docstring(tree, clean=False))
        signals = _source_signals(tree)
        if rel in CLASSIFICATIONS:
            category, rationale = CLASSIFICATIONS[rel]
        elif signals["pipeline_like_calls"]:
            category, rationale = "pipeline_orchestration_candidate", "Contains pipeline-like call names; runtime reachability not established."
        elif signals["rng_api_calls"]:
            category, rationale = "rng_bearing_unclassified", "Contains statically visible RNG API calls; requires source review."
        else:
            category, rationale = "no_static_rng_api_detected", "No listed RNG API call was found by this limited AST scan; dynamic behavior may be missed."
        inventory_item = rng_items.get(rel, {})
        entries.append({
            "path": rel, "sha256": hashlib.sha256(raw).hexdigest(),
            "classification": category, "source_review": rationale,
            "has_main_guard": any(isinstance(n, ast.Compare) and isinstance(n.left, ast.Name)
                and n.left.id == "__name__" for n in ast.walk(tree)),
            "inventory_rng_calls": inventory_item.get("seed_generation_calls", []),
            "inventory_direct_registered_family_pipeline_calls": inventory_item.get("direct_launch_calls", []),
            "confirmatory_language_audit": doc_language,
            **signals,
            "runtime_execution_reviewed": False,
        })
    categories = sorted({e["classification"] for e in entries})
    language_statuses = ("not_mentioned", "explicitly_not_claimed", "affirmative_language_present", "mixed_or_ambiguous")
    return {
        "schema": "aether.experiment-source-audit.v730",
        "status": "source_review_complete_runtime_unverified",
        "source_inventory_schema": source_inventory.get("schema"),
        "scope": "Every top-level Python file in current/v6.2/experiments; no runtime execution.",
        "experiment_sources_reviewed": len(entries),
        "rng_bearing_sources_in_prior_inventory": len(rng_items),
        "counts_by_classification": {k: sum(e["classification"] == k for e in entries) for k in categories},
        "confirmatory_language_counts": {k: sum(e["confirmatory_language_audit"]["status"] == k for e in entries) for k in language_statuses},
        "entries": entries,
        "limitations": [
            "AST call-name detection is incomplete under aliases, dynamic imports, generated code, reflection, notebooks, shell launchers, or external orchestration.",
            "A pipeline-like call name is a review signal, not proof that the call is reachable or executes.",
            "No experiment script was executed; this audit does not establish seed consumption, preregistration, or confirmatory authorization.",
            "Confirmatory-language classification is a conservative docstring phrase audit, not a semantic proof of execution status.",
        ],
        "confirmatory_authorization": False,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    ap.add_argument("--output", type=Path, default=None)
    args = ap.parse_args()
    root = args.root.resolve()
    report = build_report(root)
    out = args.output or (root / "diagnostics/experiment_source_audit_v730.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"output": str(out), "reviewed": report["experiment_sources_reviewed"],
                      "counts": report["counts_by_classification"],
                      "confirmatory_language_counts": report["confirmatory_language_counts"],
                      "status": report["status"]}, indent=2))


if __name__ == "__main__":
    main()
