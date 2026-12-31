import pytest
from aether_v6.bayes_rl_bbrl_documentation_evidence_v813 import build_documentation_evidence_ledger
from aether_v6.bayes_rl_bbrl_workflow_contract_v814 import build_workflow_contract
from aether_v6.bayes_rl_bbrl_gchain_fixture_v815 import build_gchain_faq_fixture,validate_gchain_faq_fixture
from aether_v6.bayes_rl_bbrl_build_admission_v816 import assess_build_admission

def test_evidence_ledger_scopes_claims_and_sources():
    x=build_documentation_evidence_ledger(); assert x["claim_count"]==7; assert not x["source_code_acquired"]
    assert all(c["not_established"] for c in x["claims"] if "not_established" in c)

def test_workflow_contract_has_three_ordered_stages():
    x=build_workflow_contract(prior_distribution="prior.dat",test_distribution="test.dat",agent_specification="BAMCP",experiment_name="dev",n_mdps=10,n_simulations_per_mdp=20,discount_factor=.95,horizon_limit=50,n_threads=2,refresh_frequency=10,backup_frequency=5,output_prefix="tmp/dev")
    assert [s["stage"] for s in x["stages"]]==["offline_learning","new_experiment","run_experiment"]
    assert x["argv_emitted"] is False and x["execution_authorized"] is False
    assert "exact --agent argument grammar" in x["unresolved_items"][0]

@pytest.mark.parametrize("field,value",[("n_mdps",0),("n_threads",-1),("horizon_limit",0),("backup_frequency",-1)])
def test_workflow_rejects_invalid_integer_controls(field,value):
    kw=dict(prior_distribution="p",test_distribution="t",agent_specification="a",experiment_name="e",n_mdps=10,n_simulations_per_mdp=2,discount_factor=.9,horizon_limit=20,n_threads=1,refresh_frequency=1,backup_frequency=0,output_prefix="x"); kw[field]=value
    with pytest.raises(ValueError): build_workflow_contract(**kw)

def test_workflow_rejects_invalid_discount():
    kw=dict(prior_distribution="p",test_distribution="t",agent_specification="a",experiment_name="e",n_mdps=10,n_simulations_per_mdp=2,discount_factor=1.1,horizon_limit=20,n_threads=1,refresh_frequency=1,backup_frequency=0,output_prefix="x")
    with pytest.raises(ValueError): build_workflow_contract(**kw)

def test_gchain_fixture_exact_documented_shapes_and_rows():
    x=build_gchain_faq_fixture(); v=validate_gchain_faq_fixture(x); assert v["valid"]
    assert x["n_states"]==5 and x["n_actions"]==3
    assert len(x["generalised_chain_test_distribution"]["transition_weights"])==15
    assert x["generalised_chain_test_distribution"]["transition_weights"][0]==[1,1,0,0,0]
    assert x["generalised_chain_test_distribution"]["transition_weights"][4]==[1,0,0,0,1]
    assert x["generalised_chain_test_distribution"]["reward_means"][0]==[2,0,0,0,10]

def test_gchain_detects_tampering():
    x=build_gchain_faq_fixture(); x["generalised_chain_test_distribution"]["transition_weights"][0][0]=9
    assert not validate_gchain_faq_fixture(x)["valid"]

def test_build_admission_blocked_without_source_even_with_tools():
    x=assess_build_admission(source_audit=None,tool_lookup=lambda n:"/fake/"+n)
    assert x["status"]=="blocked" and not x["build_performed"]
    assert "commit-pinned source snapshot not verified" in x["blockers"]

def test_build_admission_rejects_unknown_profile():
    with pytest.raises(ValueError): assess_build_admission(source_audit=None,profile="fast")
