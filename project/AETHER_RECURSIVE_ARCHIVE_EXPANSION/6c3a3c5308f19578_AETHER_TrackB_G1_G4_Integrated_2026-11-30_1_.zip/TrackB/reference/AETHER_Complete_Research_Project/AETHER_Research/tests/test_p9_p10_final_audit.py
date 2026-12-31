import hashlib
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

def test_p9_run_index_and_raw_result_hashes_are_complete():
    idx=json.loads((ROOT/"results/phase9/P9_RUN_INDEX.json").read_text())
    assert idx["all_experiments_completed"] is True
    assert hashlib.sha256((ROOT/idx["usage_ledger"]).read_bytes()).hexdigest()==idx["usage_ledger_sha256"]
    assert hashlib.sha256((ROOT/"prereg/freeze_integrity.json").read_bytes()).hexdigest()==idx["p8_freeze_integrity_sha256"]
    assert hashlib.sha256((ROOT/"prereg/amendment_E3_v2.json").read_bytes()).hexdigest()==idx["e3_amendment2_seed_manifest_sha256"]
    assert set(idx["results"]) == {"E1","E2","E3","E4","E5","E6","E7"}
    for exp,entry in idx["results"].items():
        p=ROOT/entry["path"]
        assert p.is_file()
        assert hashlib.sha256(p.read_bytes()).hexdigest()==entry["sha256"]
        data=json.loads(p.read_text())
        assert data["seed_role"]=="confirmatory_test"

def test_p9_seed_usage_ledger_preserves_abandoned_streams_and_completions():
    ledger=json.loads((ROOT/"results/phase9/P9_TEST_SEED_USAGE.json").read_text())
    status={x["experiment"]:x["status"] for x in ledger["runs"]}
    assert status["E1"]==status["E2"]=="completed"
    assert status["E3"]==status["E3_AMENDMENT_1"]=="abandoned_no_retry"
    assert status["E3_AMENDMENT_2"]=="completed"
    assert all(status[x]=="completed" for x in ("E4","E5","E6","E7"))

def test_p10_claim_ledger_and_analysis_bind_to_p9():
    p10=json.loads((ROOT/"results/phase10/P10_ANALYSIS_RESULTS.json").read_text())
    claims=json.loads((ROOT/"results/phase10/P10_CLAIM_LEDGER.json").read_text())
    assert all(claims[x]["status"]=="FAIL" for x in ("H1","H2","H3","H4","H5"))
    assert p10["claim_ledger"]==claims
    idx=json.loads((ROOT/"results/phase9/P9_RUN_INDEX.json").read_text())
    assert p10["p9_run_index_sha256"]==hashlib.sha256((ROOT/"results/phase9/P9_RUN_INDEX.json").read_bytes()).hexdigest()
    assert p10["p9_usage_ledger_sha256"]==hashlib.sha256((ROOT/"results/phase9/P9_TEST_SEED_USAGE.json").read_bytes()).hexdigest()
    assert p10["analysis_script_sha256"]==hashlib.sha256((ROOT/"scripts/analyze_phase10.py").read_bytes()).hexdigest()
    assert p10["claim_ledger_sha256"]==hashlib.sha256((ROOT/"results/phase10/P10_CLAIM_LEDGER.json").read_bytes()).hexdigest()
    assert p10["report_sha256"]==hashlib.sha256((ROOT/"docs/phase10/P10_CROSS_PHASE_ANALYSIS_REPORT.md").read_bytes()).hexdigest()
    assert p10["master_plan_sha256"]==idx["master_plan_sha256"]

def test_p11_novelty_audit_warns_against_unique_triage_claim():
    report=(ROOT/"docs/phase11/P11_RELATED_WORK_AND_NOVELTY_AUDIT.md").read_text()
    assert "TRIAGE: Evaluating Prospective Metacognitive Control" in report
    assert "claim firstness" in report
    assert "not a legal trademark search" in report
