import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECT_ROOT = Path(__file__).resolve().parents[3]
PILOT = PROJECT_ROOT / "external_evidence" / "BBRL" / "native_pilot_v895"


def test_v895_preregistration_exists_and_is_execution_only():
    text = (PILOT / "PREREGISTRATION_v895.md").read_text()
    assert "30 MDPs per benchmark" in text
    assert "RandomAgent only" in text
    assert "not a comparative algorithm evaluation" in text
    assert "895100/895200/895300" in text


def test_v895_all_three_benchmarks_pass_serialization_gates():
    summary = json.loads((PILOT / "PILOT_SUMMARY_v895.json").read_text())
    assert summary["acceptance"] == "PASS"
    assert summary["total_mdps"] == 90
    assert [x["benchmark"] for x in summary["benchmarks"]] == ["GC", "GDL", "Grid"]
    for result in summary["benchmarks"]:
        assert result["all_checks_pass"] is True
        assert result["parsed"]["mdp_count"] == 30
        assert result["parsed"]["rlist_count"] == 30
        assert result["parsed"]["next_mdp"] == 30
        assert result["parsed"]["reward_lengths"] == [250] * 30
        assert result["parsed"]["safe_simulations"] is True
        assert result["parsed"]["trailing_bytes"] == 0
        assert len(result["discounted_returns"]) == 30


def test_v895_no_inferential_claims_or_historical_seed_claims():
    summary = json.loads((PILOT / "PILOT_SUMMARY_v895.json").read_text())
    assert summary["classification"] == "CONTROLLED_EXECUTION_AND_SERIALIZATION_PILOT_NOT_EMPIRICAL_REPRODUCTION"
    for result in summary["benchmarks"]:
        assert result["seed_generation"] in {895100, 895200, 895300}
        assert result["seed_run"] in {895101, 895201, 895301}
