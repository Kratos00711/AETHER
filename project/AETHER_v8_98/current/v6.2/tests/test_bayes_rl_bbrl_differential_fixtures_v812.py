import pytest
from aether_v6.bayes_rl_bbrl_differential_fixtures_v812 import (
    build_differential_fixture_pack, evaluate_fixture_pair,
)

def record(action=0,value=1.0):
    return {"method":"SBOSS","seed":1,"case_id":"tiny","budget":10,
      "value_estimate":value,"policy_value":value,"decision_regret":0.0,
      "selected_action":action,"discount_factor":0.9,
      "posterior_row_sums":[1.0,1.0]}

def test_fixture_pack_builds_protocol_request():
    p=build_differential_fixture_pack()
    assert p["case_count"]==3
    assert p["request"]["case_count"]==3
    assert p["native_execution_performed"] is False
    assert p["provenance_class"]=="fixture_only"

def test_fixture_pair_checks_metrics_and_action():
    r=evaluate_fixture_pair(record(),record())
    assert r["passed"]
    assert r["native_parity_established"] is False

def test_fixture_pair_detects_action_mismatch():
    r=evaluate_fixture_pair(record(0),record(1))
    assert not r["passed"]
    assert not r["selected_action_equal"]

def test_fixture_pair_rejects_bad_semantics():
    bad=record(); bad["decision_regret"]=-1.0
    with pytest.raises(ValueError):
        evaluate_fixture_pair(bad,record())
