import pytest
from aether_v6.bayes_rl_bbrl_differential_v797 import compare_records,validate_case
def rec(**kw):
 d={"method":"SBOSS","seed":7,"case_id":"tiny-1","budget":100,"value_estimate":1.0,"policy_value":.8,"posterior_mass_sum":1.0,"decision_regret":.2}; d.update(kw); return d
def test_identical_records_pass_contract_only():
 r=compare_records(rec(),rec()); assert r["passed"] and not r["native_parity_established"]
def test_tolerance_failure_detected():
 r=compare_records(rec(),rec(value_estimate=1.1)); assert not r["passed"] and "value_estimate" in r["mismatches"]
def test_identity_mismatch_rejected():
 with pytest.raises(ValueError): compare_records(rec(),rec(seed=8))
def test_nonfinite_rejected_as_mismatch():
 r=compare_records(rec(),rec(policy_value=float("nan"))); assert not r["passed"]
def test_case_requires_reproducibility_fields():
 with pytest.raises(ValueError): validate_case({"method":"BEB-KN"})
