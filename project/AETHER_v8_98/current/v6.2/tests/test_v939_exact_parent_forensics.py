import json
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
ART = BASE / "publication" / "v9_39_exact_parent_archive_forensics"


def test_parent_archive_claim_is_not_silently_promoted():
    audit = json.loads((ART / "V9_39_AUDIT.json").read_text())
    gate = json.loads((ART / "V9_39_GATE.json").read_text())
    assert audit["parent_archive"]["sha256"] == "cafdc2ab7ff4d087ac98f50e832cec6e7541e6cf02b53614082621580680e701"
    assert audit["scan"]["json_paths"] == 2050
    assert audit["scan"]["parsed_json"] == 2049
    assert audit["scan"]["malformed_json"] == 1
    assert audit["scan"]["distinct_seed_integer_values"] == 53777
    assert audit["v917_manifest_claim"]["reproduced_exactly"] is False
    assert gate["status"] == "BLOCKED"
    assert gate["confirmatory_seed_generation_authorized"] is False


def test_scanner_has_no_random_generation_calls():
    source = (ART / "scan_parent_archive_v939.py").read_text()
    forbidden = ("random.", "secrets.", "default_rng(", "SeedSequence(")
    assert not any(token in source for token in forbidden)


def test_report_preserves_numeric_vs_stream_disjointness_distinction():
    report = (ART / "AETHER_v9_39_REPORT.md").read_text()
    assert "numeric equality screening only" in report
    assert "does not establish disjointness of RNG descendants" in report
