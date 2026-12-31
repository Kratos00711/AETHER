#!/usr/bin/env python3
"""Deterministic JSON seed-integer scan; never creates or consumes RNG state."""
import argparse
import hashlib
import json
import zipfile
from pathlib import Path


def collect_seed_descendants(value, path, out):
    if isinstance(value, bool):
        return
    if isinstance(value, int):
        out.append({"json_path": path, "value": value})
    elif isinstance(value, list):
        for i, child in enumerate(value):
            collect_seed_descendants(child, f"{path}[{i}]", out)
    elif isinstance(value, dict):
        for key, child in value.items():
            collect_seed_descendants(child, f"{path}.{key}", out)


def walk_seed_keys(value, path, out):
    if isinstance(value, dict):
        for key, child in value.items():
            child_path = f"{path}.{key}" if path else str(key)
            if "seed" in str(key).lower():
                collect_seed_descendants(child, child_path, out)
            else:
                walk_seed_keys(child, child_path, out)
    elif isinstance(value, list):
        for i, child in enumerate(value):
            walk_seed_keys(child, f"{path}[{i}]", out)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("archive", type=Path)
    ap.add_argument("--manifest", type=Path, required=True)
    ap.add_argument("--output", type=Path, default=Path("v939_scan_output.json"))
    args = ap.parse_args()
    with zipfile.ZipFile(args.archive) as z:
        names = [n for n in z.namelist() if n.lower().endswith(".json")]
        values, errors, parsed = [], [], 0
        for name in names:
            try:
                obj = json.loads(z.read(name))
            except Exception as exc:
                errors.append({"path": name, "error": str(exc)})
                continue
            parsed += 1
            found = []
            walk_seed_keys(obj, "", found)
            for item in found:
                item["archive_path"] = name
            values.extend(found)
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    roots = manifest["seeds"]
    parent_values = {x["value"] for x in values}
    root_set = set(roots)
    report = {
        "archive": str(args.archive), "archive_sha256": sha256(args.archive),
        "json_paths": len(names), "parsed_json": parsed, "errors": errors,
        "seed_integer_occurrences": len(values),
        "distinct_seed_integer_values": len(parent_values),
        "confirmatory_roots": len(roots), "unique_confirmatory_roots": len(root_set),
        "numeric_overlap_count": len(root_set & parent_values),
        "overlap_values": sorted(root_set & parent_values),
        "scanner": "all non-boolean integer descendants under keys containing 'seed' case-insensitively",
        "confirmatory_seeds_generated": False, "experiments_executed": False
    }
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
