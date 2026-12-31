"""Write the v8.88 BBRL release-linked commit evidence and validation records."""
from __future__ import annotations

import json
from pathlib import Path

from aether_v6.bayes_rl_bbrl_release_pin_v888 import build_record, validate_record

ROOT = Path(__file__).resolve().parents[1]
DIAG = ROOT / "diagnostics"
DIAG.mkdir(parents=True, exist_ok=True)
record = build_record()
validation = validate_record(record)
(DIAG / "BBRL_RELEASE_LINKED_COMMIT_EVIDENCE_v888.json").write_text(
    json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
)
(DIAG / "BBRL_RELEASE_LINKED_COMMIT_VALIDATION_v888.json").write_text(
    json.dumps(validation, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
)
print(json.dumps(validation, indent=2))
