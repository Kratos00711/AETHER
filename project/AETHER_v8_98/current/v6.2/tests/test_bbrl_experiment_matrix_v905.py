import json
from pathlib import Path
import pytest
from aether_v6.bbrl_experiment_matrix_v905 import (
    Condition, aggregate_manifest, build_plan, derive_seed, load_plan, make_condition,
    new_run_ledger, randomized_order, resume_admission, update_run, validate_matrix, write_plan, verify_artifact_bindings,
)

@pytest.fixture
def setup_matrix(tmp_path):
    inp = tmp_path / "input.dat"
    inp.write_bytes(b"immutable benchmark input")
    prior_paths = {}
    for label in ("accurate", "inaccurate"):
        prior_paths[label] = tmp_path / f"{label}.prior"
        prior_paths[label].write_bytes(label.encode())
    rows = []
    for prior in ("accurate", "inaccurate"):
        rows.append(make_condition(condition_id=f"beb-gc-{prior}", algorithm="BEBAgent",
            environment="GC", prior=prior, parameters={"beta": 1.0}, pair_id="beb-gc-pair",
            master_seed=905, input_path=inp, prior_path=prior_paths[prior]))
    return tmp_path, rows

def test_seed_derivation_is_stable_and_domain_separated():
    assert derive_seed(1, "x") == derive_seed(1, "x")
    assert derive_seed(1, "x") != derive_seed(1, "y")

def test_input_hash_is_captured(setup_matrix):
    tmp, rows = setup_matrix
    assert len(rows[0].input_sha256) == 64

def test_matrix_accepts_matched_prior_pair(setup_matrix):
    assert len(validate_matrix(setup_matrix[1])) == 2

def test_duplicate_ids_rejected(setup_matrix):
    rows = setup_matrix[1]
    with pytest.raises(ValueError, match="duplicate"):
        validate_matrix([rows[0], rows[0]])

def test_unmatched_seeds_rejected(setup_matrix):
    rows = setup_matrix[1]
    changed = Condition(**{**rows[1].__dict__, "run_seed": rows[1].run_seed + 1})
    with pytest.raises(ValueError, match="mismatched"):
        validate_matrix([rows[0], changed])

def test_unmatched_input_hash_rejected(setup_matrix):
    rows = setup_matrix[1]
    changed = Condition(**{**rows[1].__dict__, "input_sha256": "0" * 64})
    with pytest.raises(ValueError, match="mismatched"):
        validate_matrix([rows[0], changed])

def test_pair_requires_distinct_prior_labels(setup_matrix):
    rows = setup_matrix[1]
    changed = Condition(**{**rows[1].__dict__, "prior": rows[0].prior})
    with pytest.raises(ValueError, match="duplicate prior"):
        validate_matrix([rows[0], changed])

def test_bfs3_parameter_schema_is_exact(tmp_path):
    inp = tmp_path / "i"; inp.write_bytes(b"x")
    with pytest.raises(ValueError, match="exactly K"):
        make_condition(condition_id="bfs-gc-a", algorithm="BFS3Agent", environment="GC",
          prior="accurate", parameters={"K": 1, "C": 2}, pair_id="bfs-pair",
          master_seed=1, input_path=inp, prior_path=inp)

def test_beb_parameter_schema_is_exact(tmp_path):
    inp = tmp_path / "i"; inp.write_bytes(b"x")
    with pytest.raises(ValueError, match="exactly beta"):
        make_condition(condition_id="beb-gc-a", algorithm="BEBAgent", environment="GC",
          prior="accurate", parameters={"beta": 1, "x": 2}, pair_id="beb-pair",
          master_seed=1, input_path=inp, prior_path=inp)

def test_random_order_is_deterministic(setup_matrix):
    rows = setup_matrix[1]
    assert randomized_order(rows, 9) == randomized_order(rows, 9)

def test_plan_round_trip_and_hash(setup_matrix):
    tmp, rows = setup_matrix
    plan = build_plan(rows, master_seed=905, order_seed=99)
    path = tmp / "plan.json"; write_plan(plan, path)
    assert load_plan(path)["plan_sha256"] == plan["plan_sha256"]

def test_tampered_plan_rejected(setup_matrix):
    tmp, rows = setup_matrix
    plan = build_plan(rows, master_seed=905, order_seed=99)
    path = tmp / "plan.json"; write_plan(plan, path)
    data = json.loads(path.read_text()); data["conditions"][0]["prior"] = "tampered"
    path.write_text(json.dumps(data))
    with pytest.raises(ValueError, match="hash mismatch"):
        load_plan(path)

def test_incomplete_ledger_not_admitted(setup_matrix):
    _, rows = setup_matrix
    plan = build_plan(rows, master_seed=905, order_seed=99)
    report = resume_admission(plan, new_run_ledger(plan))
    assert not report["admitted"] and not report["complete"]

def test_ledger_rejects_unknown_condition(setup_matrix):
    _, rows = setup_matrix; plan = build_plan(rows, master_seed=905, order_seed=99)
    ledger = new_run_ledger(plan)
    with pytest.raises(ValueError, match="not in run ledger"):
        update_run(ledger, "unknown-condition", "RUNNING")

def test_success_requires_nonempty_result(setup_matrix, tmp_path):
    _, rows = setup_matrix; plan = build_plan(rows, master_seed=905, order_seed=99)
    ledger = new_run_ledger(plan)
    with pytest.raises(ValueError, match="non-empty"):
        update_run(ledger, rows[0].condition_id, "SUCCEEDED", result_path=tmp_path / "missing")

def test_success_hashes_result_and_closes_matrix(setup_matrix, tmp_path):
    _, rows = setup_matrix; plan = build_plan(rows, master_seed=905, order_seed=99)
    ledger = new_run_ledger(plan); result = tmp_path / "result.dat"; result.write_bytes(b"ok")
    for row in rows:
        update_run(ledger, row.condition_id, "SUCCEEDED", result_path=result)
    report = resume_admission(plan, ledger)
    assert report["admitted"] and report["succeeded"] == 2
    assert aggregate_manifest(plan, ledger)["admission"]["complete"]

def test_terminal_success_cannot_be_overwritten(setup_matrix, tmp_path):
    _, rows = setup_matrix; plan = build_plan(rows, master_seed=905, order_seed=99)
    ledger = new_run_ledger(plan); result = tmp_path / "r"; result.write_bytes(b"ok")
    update_run(ledger, rows[0].condition_id, "SUCCEEDED", result_path=result)
    with pytest.raises(ValueError, match="terminal"):
        update_run(ledger, rows[0].condition_id, "FAILED")

def test_ledger_cannot_be_reused_for_other_plan(setup_matrix):
    _, rows = setup_matrix; plan = build_plan(rows, master_seed=905, order_seed=99)
    ledger = new_run_ledger(plan); other = dict(plan); other["plan_sha256"] = "f" * 64
    with pytest.raises(ValueError, match="different plan"):
        resume_admission(other, ledger)


def test_pair_records_distinct_prior_artifact_hashes(setup_matrix):
    _, rows = setup_matrix
    assert rows[0].prior_sha256 != rows[1].prior_sha256

def test_duplicate_prior_artifact_hash_rejected(setup_matrix):
    rows = setup_matrix[1]
    changed = Condition(**{**rows[1].__dict__, "prior_sha256": rows[0].prior_sha256})
    with pytest.raises(ValueError, match="distinct prior artifacts"):
        validate_matrix([rows[0], changed])

def test_plan_rejects_missing_condition_count(setup_matrix):
    tmp, rows = setup_matrix; plan = build_plan(rows, master_seed=905, order_seed=99)
    plan["condition_count"] = 999
    with pytest.raises(ValueError, match="schema/count"):
        write_plan(plan, tmp / "bad.json")

def test_running_status_is_incomplete(setup_matrix):
    _, rows = setup_matrix; plan = build_plan(rows, master_seed=905, order_seed=99)
    ledger = new_run_ledger(plan); update_run(ledger, rows[0].condition_id, "RUNNING")
    assert not resume_admission(plan, ledger)["complete"]

def test_failed_run_can_be_retried(setup_matrix):
    _, rows = setup_matrix; plan = build_plan(rows, master_seed=905, order_seed=99)
    ledger = new_run_ledger(plan); cid = rows[0].condition_id
    update_run(ledger, cid, "FAILED"); update_run(ledger, cid, "RUNNING")
    assert ledger["runs"][cid]["attempt"] == 2

def test_succeeded_status_requires_artifact_hash(setup_matrix, tmp_path):
    _, rows = setup_matrix; plan = build_plan(rows, master_seed=905, order_seed=99)
    ledger = new_run_ledger(plan); result = tmp_path / "r"; result.write_bytes(b"data")
    update_run(ledger, rows[0].condition_id, "SUCCEEDED", result_path=result)
    assert len(ledger["runs"][rows[0].condition_id]["result_sha256"]) == 64


def test_artifact_bindings_verify_exact_hashes(setup_matrix):
    tmp, rows = setup_matrix; plan = build_plan(rows, master_seed=905, order_seed=99)
    bindings = {}
    for row in rows:
        bindings[row.condition_id] = {"input_path": tmp / "input.dat", "prior_path": tmp / f"{row.prior}.prior"}
    assert verify_artifact_bindings(plan, bindings)["admitted"]

def test_artifact_binding_detects_mutated_input(setup_matrix):
    tmp, rows = setup_matrix; plan = build_plan(rows, master_seed=905, order_seed=99)
    (tmp / "input.dat").write_bytes(b"changed")
    bindings = {r.condition_id: {"input_path": tmp / "input.dat", "prior_path": tmp / f"{r.prior}.prior"} for r in rows}
    report = verify_artifact_bindings(plan, bindings)
    assert not report["admitted"]

def test_artifact_bindings_require_complete_condition_coverage(setup_matrix):
    tmp, rows = setup_matrix; plan = build_plan(rows, master_seed=905, order_seed=99)
    bindings = {rows[0].condition_id: {"input_path": tmp / "input.dat", "prior_path": tmp / "accurate.prior"}}
    with pytest.raises(ValueError, match="cover every condition"):
        verify_artifact_bindings(plan, bindings)
