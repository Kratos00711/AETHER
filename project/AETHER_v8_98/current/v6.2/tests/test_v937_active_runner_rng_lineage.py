import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "publication/v9_37_active_runner_rng_lineage"

def test_gate_remains_blocked_without_confirmatory_authorization():
    gate = json.loads((ART / "V9_37_GATE.json").read_text())
    assert gate["decision"] == "STAGE_2_BLOCKED"
    assert gate["stage3_authorized"] is False
    assert gate["confirmatory_seed_generation_authorized"] is False
    assert gate["experiment_execution_authorized"] is False

def test_manifest_records_development_runner_and_limitations():
    m = json.loads((ART / "V9_37_MANIFEST.json").read_text())
    paths = {x["path"] for x in m["source_files"]}
    assert "src/aether_v6/bmps_paired_resource_runner_v921.py" in paths
    assert "src/aether_v6/aether_bmps_adapter_v919.py" in paths
    assert m["claims"]["global_seed_disjointness_established"] is False
    assert m["claims"]["runtime_execution_reviewed"] is False

def test_report_does_not_claim_confirmatory_execution():
    text = (ART / "AETHER_v9_37_REPORT.md").read_text()
    assert "No seeds were generated" in text
    assert "No candidate runner was executed" in text
    assert "Stage 3 admission: **blocked**" in text
