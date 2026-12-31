"""Verify the requested Python 3.13.5 runtime and pinned package environment."""
from __future__ import annotations
import importlib.metadata as md
import re
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
EXPECTED_RUNTIME = (3, 13, 5)
lock = ROOT / "requirements-py313.lock"
problems: list[str] = []
if sys.version_info[:3] != EXPECTED_RUNTIME:
    problems.append(f"Expected CPython {'.'.join(map(str, EXPECTED_RUNTIME))}; got {sys.version.split()[0]}")
for line in lock.read_text(encoding="utf-8").splitlines():
    line = line.strip()
    if not line or line.startswith("#"):
        continue
    m = re.fullmatch(r"([A-Za-z0-9_.-]+)==([^;]+)", line)
    if not m:
        problems.append(f"Non-exact or unsupported lock entry: {line}")
        continue
    name, expected = m.groups()
    try:
        actual = md.version(name)
    except md.PackageNotFoundError:
        problems.append(f"Missing locked package: {name}=={expected}")
        continue
    if actual != expected:
        problems.append(f"Version mismatch for {name}: expected {expected}, found {actual}")
if problems:
    print("RUNTIME/LOCK CHECK FAILED")
    for item in problems:
        print(f" - {item}")
    raise SystemExit(1)
print(f"RUNTIME/LOCK CHECK PASSED: Python {'.'.join(map(str, EXPECTED_RUNTIME))}")
print(f"Exact-pinned distributions verified: {sum(1 for x in lock.read_text().splitlines() if x.strip() and not x.startswith('#'))}")
