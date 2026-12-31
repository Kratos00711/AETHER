"""Evidence-integrity tests for the v8.96 BEB common-test-MDP pilot."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PILOT = ROOT / "external_evidence" / "BBRL" / "native_pilot_v896"


def _summary():
    return json.loads((PILOT / "V8_96C_PAIRED_SEED_SUMMARY.json").read_text())


def test_v896c_has_all_three_benchmarks_and_six_runs():
    data = _summary()
    assert data["agent"] == "BEBAgent"
    assert data["beta"] == 1.0
    assert data["mdps_per_benchmark"] == 30
    assert data["run_seed_paired_within_benchmark"] is True
    assert data["test_mdp_file_byte_identical_within_pair"] is True
    assert len(data["benchmarks"]) == 3
    assert len(data["runs"]) == 12
    assert data["all_parser_checks_pass"] is True


def test_v896c_pair_conditions_share_seed_and_test_mdp_hash():
    data = _summary()
    for benchmark in data["benchmarks"]:
        assert benchmark["same_test_mdp_file"] is True
        assert benchmark["same_seed"] in (896110, 896120, 896130)
        assert len(benchmark["accurate_returns"]) == 30
        assert len(benchmark["inaccurate_returns"]) == 30


def test_v896c_all_serialized_results_pass_integrity_gates():
    data = _summary()
    for run in data["runs"]:
        assert run["exit_code"] == 0
        assert run["timeout"] is False
    for benchmark in ("GC", "GDL", "Grid"):
        for prior in ("accurate", "inaccurate"):
            path = PILOT / "parsed" / f"v896c-{benchmark}-BEB-beta1-{prior}.json"
            result = json.loads(path.read_text())
            assert result["all_checks_pass"] is True
            assert result["parsed"]["mdp_count"] == 30
            assert result["parsed"]["rlist_count"] == 30
            assert result["parsed"]["next_mdp"] == 30
            assert result["parsed"]["reward_lengths"] == [250] * 30
            assert result["parsed"]["safe_simulations"] is True
            assert result["parsed"]["trailing_bytes"] == 0
