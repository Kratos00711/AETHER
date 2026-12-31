import pytest
from aether_v6.bayes_rl_bbrl_paper_model_v817 import build_paper_model_contract
from aether_v6.bayes_rl_bbrl_estimator_protocol_v818 import build_estimator_protocol
from aether_v6.bayes_rl_bbrl_timing_semantics_v819 import build_timing_contract
from aether_v6.bayes_rl_bbrl_protocol_audit_v820 import build_protocol_audit
def test_model_contract_distinguishes_mdp_from_distribution():
 x=build_paper_model_contract(); assert x["mdp"]["unknown_component_in_paper_setting"]=="transition_function_f"
 assert "candidate MDPs" in x["bayesian_model"]["prior"]
 assert x["bayesian_model"]["accurate_prior"] != x["bayesian_model"]["inaccurate_prior"]
def test_estimator_has_one_trajectory_per_sampled_mdp():
 x=build_estimator_protocol(20,50,.9,2.0); assert x["n_mdps"]==20 and x["trajectories_per_mdp"]==1
 assert x["conservative_tail_bound"] == pytest.approx(2*.9**50/.1)
def test_estimator_rejects_invalid_controls():
 with pytest.raises(ValueError): build_estimator_protocol(0,10,.9,1)
 with pytest.raises(ValueError): build_estimator_protocol(10,0,.9,1)
 with pytest.raises(ValueError): build_estimator_protocol(10,10,1,1)
def test_timing_contract_does_not_claim_hard_budget():
 x=build_timing_contract(); assert "post hoc" in x["paper_policy"] and "not a hard online stopping budget" in x["fairness_implication"]
def test_integrated_audit_keeps_native_parity_blocked():
 x=build_protocol_audit(); assert not x["source_access"]["upstream_cpp_source_acquired"]
 assert x["research_gate_effect"].startswith("none") and len(x["open_items"])>=4
