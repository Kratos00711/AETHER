import math
import pytest
from aether_v6.bayes_rl_bbrl_statistical_guardrails_v829 import (
 audit_observation_hierarchy, paired_differences, paired_bootstrap_ci,
 paired_sign_flip_test, holm_adjust, paired_effect_size, missingness_audit,
 paired_normal_power_plan, seed_provenance, validate_preregistration,
 build_guardrail_report,
)

def rows():
 return ([{"mdp_id":f"m{i}","trajectory_id":"t0","algorithm":"A","return":float(i+2)} for i in range(6)] +
         [{"mdp_id":f"m{i}","trajectory_id":"t0","algorithm":"B","return":float(i+1)} for i in range(6)])

def test_hierarchy_passes_one_trajectory_per_mdp():
 assert audit_observation_hierarchy(rows())["admission"] == "PASS"

def test_hierarchy_fails_repeated_mdp_under_iid_policy():
 x=rows(); x.append({"mdp_id":"m0","trajectory_id":"t1","algorithm":"A","return":3.0})
 r=audit_observation_hierarchy(x)
 assert r["admission"]=="FAIL_CLOSED"
 assert any(v["type"]=="repeated_mdp_pseudoreplication_risk" for v in r["violations"])

def test_paired_alignment_and_direction():
 r=paired_differences(rows()[:6],rows()[6:])
 assert r["differences"]==[1.0]*6 and r["n_pairs"]==6
 with pytest.raises(ValueError): paired_differences(rows()[:5],rows()[6:])

def test_paired_duplicate_rejected():
 a=rows()[:6]+[rows()[0]]
 with pytest.raises(ValueError): paired_differences(a,rows()[6:])

def test_bootstrap_is_reproducible_and_contains_constant_effect():
 a=paired_bootstrap_ci([1]*8,n_resamples=1000,seed=9)
 b=paired_bootstrap_ci([1]*8,n_resamples=1000,seed=9)
 assert a==b and a["interval"]==[1.0,1.0]

def test_sign_flip_exact_and_directional():
 r=paired_sign_flip_test([1,1,1],alternative="greater")
 assert r["mode"]=="exact_sign_flip" and r["p_value"]==0.125

def test_holm_adjustment_monotone_and_bounded():
 r=holm_adjust([0.01,0.04,0.03])
 assert r["holm_adjusted_p_values"]==pytest.approx([0.03,0.06,0.06])
 assert all(0<=p<=1 for p in r["holm_adjusted_p_values"])

def test_effect_size_reports_paired_dz():
 r=paired_effect_size([1,2,3])
 assert math.isclose(r["cohens_dz"],2/math.sqrt(1))

def test_missingness_fails_closed():
 r=missingness_audit(rows()[:-1],expected_mdp_ids=[f"m{i}" for i in range(6)],algorithms=["A","B"])
 assert r["admission"]=="FAIL_CLOSED"

def test_power_plan_is_integer_and_monotonic():
 a=paired_normal_power_plan(sd_difference=1,detectable_difference=.5)
 b=paired_normal_power_plan(sd_difference=1,detectable_difference=.25)
 assert isinstance(a["approximate_pairs"],int) and b["approximate_pairs"]>a["approximate_pairs"]

def test_seed_provenance_is_stable():
 assert seed_provenance(42)==seed_provenance(42)
 assert seed_provenance(42)["provenance_sha256"] != seed_provenance(43)["provenance_sha256"]

def test_preregistration_manifest_blocks_missing_fields():
 assert validate_preregistration({})["admission"]=="BLOCKED"

def test_integrated_report_is_analysis_ready_not_gate_pass():
 r=build_guardrail_report(rows(),algorithm_a="A",algorithm_b="B",expected_mdp_ids=[f"m{i}" for i in range(6)])
 assert r["admission"]=="ANALYSIS_READY_NOT_GATE_PASS"
 assert r["bootstrap_ci"]["interval"][0] <= 1 <= r["bootstrap_ci"]["interval"][1]

def test_integrated_report_blocks_repeated_mdp_records():
 x=rows(); x.append({"mdp_id":"m0","trajectory_id":"t1","algorithm":"A","return":3})
 r=build_guardrail_report(x,algorithm_a="A",algorithm_b="B",expected_mdp_ids=[f"m{i}" for i in range(6)])
 assert r["admission"]=="BLOCKED"

def test_invalid_alpha_and_bootstrap_count_rejected():
 with pytest.raises(ValueError): paired_normal_power_plan(sd_difference=1,detectable_difference=1,alpha=.8)
 with pytest.raises(ValueError): paired_bootstrap_ci([1,2],n_resamples=10)

def test_empty_hierarchy_and_empty_pairs_rejected():
 with pytest.raises(ValueError): audit_observation_hierarchy([])
 with pytest.raises(ValueError): paired_differences([],[])

def test_zero_variance_effect_size_is_json_safe():
 import json
 r=paired_effect_size([1,1,1])
 assert r["cohens_dz"] is None and r["effect_size_status"]=="undefined_zero_variance"
 json.dumps(r,allow_nan=False)
