import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_e3_amendment_retires_original_roots_and_uses_disjoint_seed_family():
    amendment = json.loads((ROOT / "prereg/amendment_E3_v1.json").read_text())
    original = json.loads((ROOT / "prereg/seed_manifest_test.json").read_text())
    retired = set(amendment["retired_original_e3_roots"])
    fresh = set(amendment["new_confirmatory_seed_roots"])
    assert retired.isdisjoint(fresh)
    assert retired == {
        original["experiments"]["E3"]["equal_simulation_budget"][n]["seed_base"]
        for n in ("4", "16", "64", "256")
    } | {
        original["experiments"]["E3"]["equal_wallclock"]["seed_base"],
        original["experiments"]["E3"]["trend_bootstrap_seed"],
    }
    assert amendment["sample_sizes_unchanged"] == {
        "N4": 117, "N16": 117, "N64": 117, "N256": 40, "wallclock_per_N": 30
    }


def test_e3_amendment_configs_and_sources_are_hash_bound():
    amendment = json.loads((ROOT / "prereg/amendment_E3_v1.json").read_text())
    for rel, digest in amendment["config_sha256"].items():
        assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == digest
    for rel, digest in amendment["source_sha256"].items():
        assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == digest


def test_original_e3_attempt_is_not_replayed_and_e1_e2_are_preserved():
    ledger = json.loads((ROOT / "results/phase9/P9_TEST_SEED_USAGE.json").read_text())
    status = {r["experiment"]: r["status"] for r in ledger["runs"]}
    assert status["E1"] == "completed"
    assert status["E2"] == "completed"
    assert status["E3"] == "abandoned_no_retry"
    assert status["E3_AMENDMENT_1"] == "abandoned_no_retry"
    assert status["E3_AMENDMENT_2"] == "completed"
    assert all(status[x] == "completed" for x in ("E4", "E5", "E6", "E7"))


def test_e3_amendment_2_uses_historical_precision_sample_sizes_and_fresh_roots():
    amendment = json.loads((ROOT / "prereg/amendment_E3_v2.json").read_text())
    p8 = json.loads((ROOT / "prereg/seed_manifest_test.json").read_text())
    a1 = json.loads((ROOT / "prereg/amendment_E3_v1.json").read_text())
    expected = {"4": 30, "16": 30, "64": 117, "256": 40}
    assert {n: amendment["equal_budget"][n]["n_seeds"] for n in expected} == expected
    old_roots = set(p8["experiments"]["E3"]["equal_simulation_budget"][n]["seed_base"] for n in expected)
    old_roots.add(p8["experiments"]["E3"]["equal_wallclock"]["seed_base"])
    old_roots.add(p8["experiments"]["E3"]["trend_bootstrap_seed"])
    old_roots.update(a1["new_confirmatory_seed_roots"])
    assert old_roots.isdisjoint(set(amendment["new_confirmatory_seed_roots"]))
    assert len(amendment["equal_wallclock"]["scenario_seeds"]) == 120
    for rel, digest in amendment["config_sha256"].items():
        assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == digest
    for rel, digest in amendment["source_sha256"].items():
        assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == digest
