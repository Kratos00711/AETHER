import math, pytest
from aether_v6.bayes_rl_bbrl_confidence_interval_v825 import compare_intervals
from aether_v6.bayes_rl_bbrl_source_conformance_v826 import checklist
from aether_v6.bayes_rl_bbrl_protocol_audit_v827 import build_protocol_audit

def test_interval_preserves_paper_and_conventional_formula():
 r=compare_intervals([1,2,3,4,5])
 assert r["n_mdp_level_observations"]==5
 assert r["paper_printed_expression"]["formula"]=="mean +/- 2*sigma/N"
 assert math.isclose(r["paper_printed_expression"]["half_width"],2*math.sqrt(2.5)/5)
 assert math.isclose(r["conventional_normal_mean_interval"]["half_width"],1.959963984540054*math.sqrt(2.5)/math.sqrt(5))
 assert r["half_width_ratio_conventional_to_printed"]>2

def test_interval_rejects_invalid_inputs():
 with pytest.raises(ValueError): compare_intervals([1])
 with pytest.raises(ValueError): compare_intervals([1,float('nan')])
 with pytest.raises(ValueError): compare_intervals([1,2],confidence=1)

def test_conformance_gate_is_blocked_not_claimed():
 r=checklist()
 assert r["admission"].startswith("NO_NATIVE_BUILD")
 assert next(x for x in r["required_before_native_parity"] if x["item"]=="immutable_upstream_commit")["status"]=="BLOCKED"

def test_integrated_audit_keeps_both_protocols():
 r=build_protocol_audit()
 assert r["section_3_1_interval"]["paper_formula"]=="mean +/- 2*sigma/N"
 assert r["section_3_2_paired_test"]["one_sided"] is True
