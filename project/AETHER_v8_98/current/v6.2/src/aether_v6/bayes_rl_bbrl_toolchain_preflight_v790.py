"""Non-invasive toolchain preflight for a future pinned BBRL native build.

Only tool version probes are executed. No source configure/build/test command is run.
"""
from __future__ import annotations
import argparse, hashlib, json, platform, shutil, subprocess, sys, time
from pathlib import Path

TOOLS = {
    "cmake": ("cmake", ["--version"]),
    "cxx": ("c++", ["--version"]),
    "gxx": ("g++", ["--version"]),
    "clangxx": ("clang++", ["--version"]),
    "make": ("make", ["--version"]),
    "ninja": ("ninja", ["--version"]),
    "pkg_config": ("pkg-config", ["--version"]),
    "git": ("git", ["--version"]),
    "clang_tidy": ("clang-tidy", ["--version"]),
    "cppcheck": ("cppcheck", ["--version"]),
}
EXCLUDED_DIRS = {".git", "build", "cmake-build-debug", "cmake-build-release", "__pycache__"}

def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def _tree_digest(source_root: str | Path) -> dict:
    root = Path(source_root).resolve()
    if not root.is_dir():
        raise FileNotFoundError(f"source root is not a directory: {root}")
    h = hashlib.sha256(); count = 0; total = 0
    for p in sorted(root.rglob("*")):
        if any(part in EXCLUDED_DIRS for part in p.relative_to(root).parts):
            continue
        if p.is_symlink() or not p.is_file():
            continue
        rel = p.relative_to(root).as_posix().encode("utf-8")
        data = p.read_bytes()
        h.update(len(rel).to_bytes(8, "big")); h.update(rel)
        h.update(len(data).to_bytes(8, "big")); h.update(data)
        count += 1; total += len(data)
    return {"label": root.name, "absolute_path_recorded": False,
            "file_count": count, "total_bytes": total, "sha256": h.hexdigest(),
            "excluded_directory_names": sorted(EXCLUDED_DIRS)}

def _probe(name: str, executable: str, args: list[str]) -> dict:
    path = shutil.which(executable)
    item = {"name": name, "executable": executable, "available": bool(path),
            "resolved_path": path, "version_command": [executable, *args],
            "version_exit_code": None, "version_first_line": None, "probe_error": None}
    if not path:
        return item
    try:
        p = subprocess.run([path, *args], capture_output=True, text=True,
                           timeout=5, check=False, env={"PATH": __import__("os").environ.get("PATH", "")})
        item["version_exit_code"] = p.returncode
        output = (p.stdout or p.stderr).strip().splitlines()
        item["version_first_line"] = output[0][:300] if output else ""
    except (OSError, subprocess.TimeoutExpired) as exc:
        item["probe_error"] = type(exc).__name__ + ": " + str(exc)[:240]
    return item

def run_preflight(output_dir: str | Path, source_root: str | Path | None = None,
                  pkg_config_packages: list[str] | None = None) -> dict:
    out = Path(output_dir); out.mkdir(parents=True, exist_ok=True)
    probes = [_probe(k, exe, args) for k, (exe, args) in TOOLS.items()]
    by_name = {x["name"]: x for x in probes}
    pkg_results = []
    for package in pkg_config_packages or []:
        if not package or package.startswith("-"):
            raise ValueError(f"invalid pkg-config package name: {package!r}")
        pkg = by_name["pkg_config"]
        result = {"package": package, "checked": pkg["available"], "available": None,
                  "version": None, "error": None}
        if pkg["available"]:
            try:
                p = subprocess.run([pkg["resolved_path"], "--modversion", package],
                                   capture_output=True, text=True, timeout=5, check=False)
                result["available"] = p.returncode == 0
                result["version"] = p.stdout.strip().splitlines()[0][:200] if p.returncode == 0 and p.stdout.strip() else None
                if p.returncode != 0: result["error"] = (p.stderr.strip() or f"exit {p.returncode}")[:240]
            except (OSError, subprocess.TimeoutExpired) as exc:
                result["error"] = type(exc).__name__ + ": " + str(exc)[:240]
        pkg_results.append(result)
    source = _tree_digest(source_root) if source_root is not None else None
    required = ["cmake", "cxx"]
    missing = [x for x in required if not by_name[x]["available"] or by_name[x]["version_exit_code"] != 0]
    report = {
        "schema": "aether.bbrl.toolchain_preflight.v790",
        "platform": {"system": platform.system(), "release": platform.release(),
                     "machine": platform.machine(), "python": sys.version.split()[0]},
        "source_snapshot": source,
        "tool_probes": probes, "pkg_config_packages": pkg_results,
        "minimum_preflight": {"required_tools": required, "missing_or_failed": missing,
                               "ready_for_cmake_configure_attempt": not missing},
        "execution_scope": {"tool_version_probes_executed": True,
                             "source_configure_executed": False, "source_build_executed": False,
                             "source_tests_executed": False, "network_access_attempted": False,
                             "native_buildability_established": False,
                             "native_algorithm_parity_established": False},
        "limitations": ["Tool presence/version probes do not establish ABI or dependency compatibility.",
                        "CMake configure/build has intentionally not been executed.",
                        "pkg-config checks are performed only for explicitly supplied package names.",
                        "A successful native build and method-specific conformance tests remain necessary."]}
    (out/"AETHER_BBRL_TOOLCHAIN_PREFLIGHT_v790.json").write_text(json.dumps(report, indent=2, sort_keys=True)+"\n", encoding="utf-8")
    lines = ["# BBRL toolchain preflight (v7.90)", "",
             f"- Platform: {report['platform']['system']} / {report['platform']['machine']}",
             f"- Ready for a CMake configure attempt: **{not missing}**", "", "## Tool probes", ""]
    lines += [f"- `{x['executable']}`: {'available' if x['available'] else 'missing'} — {x['version_first_line'] or x['probe_error'] or 'no version output'}" for x in probes]
    lines += ["", "## Explicit pkg-config package checks", ""]
    lines += [f"- `{x['package']}`: {x['version'] if x['available'] else ('missing' if x['available'] is False else 'not checked')}" for x in pkg_results] or ["- None requested."]
    if source: lines += ["", "## Source snapshot", "", f"- Files: {source['file_count']}", f"- Bytes: {source['total_bytes']}", f"- Tree SHA-256: `{source['sha256']}`"]
    lines += ["", "## Scope and limitations", "", "No source configure, compilation, tests, or network access was performed.", "", *[f"- {x}" for x in report["limitations"]], ""]
    (out/"AETHER_BBRL_TOOLCHAIN_PREFLIGHT_v790.md").write_text("\n".join(lines), encoding="utf-8")
    return report

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("output_dir"); ap.add_argument("--source-root")
    ap.add_argument("--pkg-config-package", action="append", default=[])
    args = ap.parse_args()
    report = run_preflight(args.output_dir, args.source_root, args.pkg_config_package)
    print(json.dumps({"ready_for_cmake_configure_attempt": report["minimum_preflight"]["ready_for_cmake_configure_attempt"],
                      "missing_or_failed": report["minimum_preflight"]["missing_or_failed"],
                      "report": str(Path(args.output_dir)/"AETHER_BBRL_TOOLCHAIN_PREFLIGHT_v790.json")}, indent=2))
    return 0
if __name__ == "__main__": raise SystemExit(main())
