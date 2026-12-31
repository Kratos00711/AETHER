import json
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
ART = BASE / "publication" / "v9_40_rng_domain_audit"

def test_inventory_is_scoped_and_has_source_hashes():
    data=json.loads((ART/"V9_40_RNG_CALLSITE_INVENTORY.json").read_text())
    assert data["summary"]["python_files_seen"] > 0
    assert data["summary"]["ast_callsite_records"] > 0
    assert all(len(x["file_sha256"]) == 64 for x in data["callsites"])

def test_paired_runner_uint32_handoff_is_recorded():
    data=json.loads((ART/"V9_40_RNG_CALLSITE_INVENTORY.json").read_text())
    hits=[x for x in data["callsites"] if x["path"].endswith("bmps_paired_resource_runner_v921.py") and "uint32" in x["source_line"]]
    assert hits

def test_gate_fails_closed():
    gate=json.loads((ART/"V9_40_GATE.json").read_text())
    assert gate["stage2_frozen"] is False
    assert gate["stage3_authorized"] is False
    assert gate["confirmatory_seed_generation_authorized"] is False
    assert gate["experiments_executed"] is False

def test_bmps_protocol_collision_guard_is_present_in_source():
    source=(BASE/"src/aether_v6/bmps_protocol.py").read_text()
    assert "duplicate episode seed within training partition" in source
    assert "episode seed collision across data partitions" in source

def test_no_seed_generation_added_to_audit_artifact():
    source=(ART/"V9_40_RNG_CALLSITE_INVENTORY.json").read_text()
    assert '"no_seeds_generated": true' not in source
