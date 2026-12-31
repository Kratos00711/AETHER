import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from aether_v6.bayes_rl_bbrl_protocol_audit_v851 import audit_protocol_manifest, make_source_evidence_record, protocol_comparison_matrix

def base(mode="historical_bbrl"):
 return {"comparison_mode":mode,"n_mdps":500,"simulations_per_mdp":1,"same_mdp_panel_for_all_methods":True,
 "time_protocol":"retrospective_offline_and_online_measurement" if mode=="historical_bbrl" else "prospective_matched_resource_budget",
 "algorithm_selection_protocol":"single_frozen_configuration","primary_estimand":"mean paired return difference",
 "source_revision":"unresolved","source_archive_sha256":"unavailable","supplement_status":"NOT_ACQUIRED",
 "inferential_unit":"mdp","agent_side_hard_budget":False if mode=="historical_bbrl" else True}

def test_historical_protocol_declaration_not_source_conformance():
 r=audit_protocol_manifest(base()); assert r["admission"]=="PROTOCOL_DECLARED_NOT_SOURCE_CONFORMANT"; assert not r["errors"]; assert r["warnings"]

def test_historical_protocol_rejects_multiple_trajectories_per_mdp():
 m=base(); m["simulations_per_mdp"]=5; r=audit_protocol_manifest(m); assert r["admission"]=="BLOCKED"

def test_historical_protocol_rejects_hard_budget_claim():
 m=base(); m["agent_side_hard_budget"]=True; r=audit_protocol_manifest(m); assert r["admission"]=="BLOCKED"

def test_budget_matched_mode_is_explicit_extension():
 r=audit_protocol_manifest(base("aether_budget_matched")); assert r["admission"]=="PROTOCOL_DECLARED_NOT_SOURCE_CONFORMANT"; assert any("prospective AETHER" in w for w in r["warnings"])

def test_budget_matched_mode_requires_enforced_budget():
 m=base("aether_budget_matched"); m["agent_side_hard_budget"]=False; assert audit_protocol_manifest(m)["admission"]=="BLOCKED"

def test_unpaired_mdp_panel_rejected():
 m=base(); m["same_mdp_panel_for_all_methods"]=False; assert audit_protocol_manifest(m)["admission"]=="BLOCKED"

def test_confirmatory_panel_reuse_rejected():
 m=base(); m["algorithm_selection_protocol"]="select_best_on_confirmatory_panel"; assert audit_protocol_manifest(m)["admission"]=="BLOCKED"

def test_grid_selection_requires_independent_confirmation():
 m=base(); m["algorithm_selection_protocol"]="predeclared_grid_selected_on_tuning_panel"; m["independent_confirmatory_panel"]=False; assert audit_protocol_manifest(m)["admission"]=="BLOCKED"

def test_non_significance_not_equivalence_without_margin():
 m=base(); m["equivalence_claim"]=True; assert audit_protocol_manifest(m)["admission"]=="BLOCKED"

def test_article_facts_and_source_gaps_are_separate():
 e=make_source_evidence_record(); assert e["source_supported_facts"]["simulations_per_mdp_in_documented_cli"]==1; assert e["s2_pdf_bytes_verified"] is False; assert e["native_parity"] is False

def test_protocol_matrix_separates_historical_and_extension():
 m=protocol_comparison_matrix(); assert m["historical_bbrl"]["agent_budget"]=="none"; assert m["aether_budget_matched"]["agent_budget"]=="explicit and enforced"
