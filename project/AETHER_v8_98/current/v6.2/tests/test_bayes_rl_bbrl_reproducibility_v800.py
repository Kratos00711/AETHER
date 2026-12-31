import pytest
from aether_v6.bayes_rl_bbrl_reproducibility_v800 import canonical_case_set, build_run_manifest

def cases(): return [{"method":"SBOSS","seed":2,"case_id":"b","budget":50},{"method":"BEB-KN","seed":1,"case_id":"a","budget":10}]

def test_case_set_order_independent(): assert canonical_case_set(cases())["sha256"]==canonical_case_set(list(reversed(cases())))["sha256"]
def test_duplicate_identity_rejected():
 x=cases(); x.append(x[0])
 with pytest.raises(ValueError,match="duplicate"): canonical_case_set(x)
def test_bad_case_rejected():
 with pytest.raises(ValueError): canonical_case_set([{"method":"X","seed":1,"case_id":"x","budget":1}])
def test_manifest_never_claims_parity():
 cs=canonical_case_set(cases()); m=build_run_manifest(case_set=cs,reference_digest="a"*64,native_digest=None,toolchain={},environment={})
 assert m["execution_status"]=="not_run" and not m["native_parity_established"] and not m["native_available"]
def test_native_digest_is_recorded_not_verified():
 cs=canonical_case_set(cases()); m=build_run_manifest(case_set=cs,reference_digest="a"*64,native_digest="b"*64,toolchain={},environment={})
 assert m["native_available"] and m["evidence_class"]=="fixture_or_plan_only"
