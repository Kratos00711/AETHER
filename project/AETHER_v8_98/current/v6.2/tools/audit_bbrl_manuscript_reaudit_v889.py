"""Write v8.89 BBRL manuscript and source-aware paired-Z audit records."""
from __future__ import annotations

import json
from pathlib import Path

from aether_v6.bayes_rl_bbrl_historical_z_v889 import analyze_bbrl_paired_sampled_z_v889
from aether_v6.bayes_rl_bbrl_manuscript_reaudit_v889 import (
    build_reaudit_record,
    validate_reaudit_record,
)

ROOT = Path(__file__).resolve().parents[1]
DIAG = ROOT / "diagnostics"
DIAG.mkdir(parents=True, exist_ok=True)
record = build_reaudit_record()
validation = validate_reaudit_record(record)
(DIAG / "BBRL_ORBI_MANUSCRIPT_REAUDIT_v889.json").write_text(
    json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
)
(DIAG / "BBRL_ORBI_MANUSCRIPT_REAUDIT_VALIDATION_v889.json").write_text(
    json.dumps(validation, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
)

# Deterministic software fixture only: this is not a BBRL paper result.
mdp_ids_a = [f"synthetic-mdp-{i:02d}" for i in range(30)]
scores_a = [2.0] * 15 + [1.0] * 15
mdp_ids_b = list(reversed(mdp_ids_a))
scores_b = [0.0] * 30
z_fixture = analyze_bbrl_paired_sampled_z_v889(
    mdp_ids_a, scores_a, mdp_ids_b, scores_b
)
z_fixture["fixture_classification"] = "synthetic unit-test fixture only; not empirical evidence or a reproduced BBRL result"
(DIAG / "BBRL_HISTORICAL_PAIRED_Z_TEST_FIXTURE_v889.json").write_text(
    json.dumps(z_fixture, indent=2, ensure_ascii=False, allow_nan=False).replace("Infinity", '"Infinity"') + "\n",
    encoding="utf-8",
)
print(json.dumps(validation, indent=2))
print(json.dumps({
    "paired_z_fixture_n": z_fixture["pairing"]["n_pairs"],
    "source_n_ge_30_condition": z_fixture["test"]["source_N_ge_30_condition_satisfied"],
    "fixture_classification": z_fixture["fixture_classification"],
}, indent=2))
