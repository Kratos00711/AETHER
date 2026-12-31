"""Prevent confirmatory seed roots from leaking into development configs.

The test is intentionally generic: once Stage 5 creates a confirmatory manifest,
populate `prereg/confirmatory_seed_roots.json`. Any config containing one of those
roots must carry an explicit frozen marker and live under a frozen config path.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG_ROOT = ROOT / "configs" / "trackB"
ROOTS_FILE = ROOT / "prereg" / "confirmatory_seed_roots.json"


def test_confirmatory_roots_never_appear_in_non_frozen_configs() -> None:
    if not ROOTS_FILE.exists():
        roots: list[str] = []
    else:
        payload = json.loads(ROOTS_FILE.read_text(encoding="utf-8"))
        roots = [str(x) for x in payload.get("roots", [])]
    if not roots:
        return

    violations: list[str] = []
    for path in CONFIG_ROOT.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in {".yaml", ".yml", ".json", ".toml"}:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        found = [root for root in roots if root in text]
        if not found:
            continue
        frozen_path = "frozen" in path.parts or path.name.startswith("frozen_")
        frozen_marker = "prereg-freeze-trackB" in text
        if not (frozen_path and frozen_marker):
            violations.append(f"{path.relative_to(ROOT)} contains {found}")
    assert not violations, "Confirmatory roots leaked into non-frozen config(s): " + "; ".join(violations)
