from aether_v6.bayes_rl_bbrl_documentation_evidence_v813 import build_documentation_evidence_ledger
from aether_v6.bayes_rl_bbrl_workflow_contract_v814 import build_workflow_contract
from aether_v6.bayes_rl_bbrl_gchain_fixture_v815 import build_gchain_faq_fixture,validate_gchain_faq_fixture
from aether_v6.bayes_rl_bbrl_build_admission_v816 import assess_build_admission

def test_documented_chain_to_build_gate_integration():
    ledger=build_documentation_evidence_ledger()
    plan=build_workflow_contract(prior_distribution="UGC.dat",test_distribution="GC.dat",agent_specification="BAMCP",experiment_name="GChain-doc-fixture",n_mdps=5,n_simulations_per_mdp=10,discount_factor=.95,horizon_limit=100,n_threads=1,refresh_frequency=1,backup_frequency=0,output_prefix="tmp/gc")
    fixture=build_gchain_faq_fixture(); valid=validate_gchain_faq_fixture(fixture)
    admission=assess_build_admission(source_audit=None,tool_lookup=lambda _:"/placeholder")
    assert ledger["claim_count"]==7 and valid["valid"] and len(plan["stages"])==3
    assert admission["status"]=="blocked"
    assert not fixture["native_execution_performed"] and not admission["binary_executed"]
