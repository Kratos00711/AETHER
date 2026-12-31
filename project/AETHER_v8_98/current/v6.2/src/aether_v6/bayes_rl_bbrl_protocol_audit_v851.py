"""Source-aware audit of the published BBRL experimental protocol.

This module encodes facts visible in the 2016 article text, not claims about
unretrieved S2/S3 bytes or unbuilt native source. It separates faithful
historical-protocol reproduction from AETHER's prospective resource-matched
comparisons. It is an admission/audit utility, not an experiment runner.
"""
from __future__ import annotations
import hashlib, json

SCHEMA = "aether.bbrl.paper_protocol_audit.v851_v860"
PAPER_DOI = "10.1371/journal.pone.0157088"
S2_DOI = "10.1371/journal.pone.0157088.s002"
S3_DOI = "10.1371/journal.pone.0157088.s003"

PAPER_FACTS = {
    "evaluation_unit": "sampled_mdp",
    "simulations_per_mdp_in_documented_cli": 1,
    "test_distribution_sample_size": "N MDPs",
    "offline_time_recorded": True,
    "online_time_recorded_per_trajectory": True,
    "computation_budget_given_to_agents": False,
    "time_comparison": "retrospective_frontier_under_offline_and_online_time_bounds",
    "parameterization": "reasonable_parameter_values_and_all_combinations",
    "selection": "best_average_performance_agent_within_constraints_then_paired_sampled_z_test",
    "paired_test_supplement": S3_DOI,
    "distribution_detail_supplement": S2_DOI,
}


def _canonical_digest(obj):
    raw=json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def audit_protocol_manifest(manifest):
    """Check a declared reproduction against source-supported design facts.

    Modes:
      historical_bbrl: preserve one trajectory per MDP and retrospective time
        characterization; do not inject a fixed agent-side runtime budget.
      aether_budget_matched: explicitly label as a prospective extension, not
        a byte-faithful reproduction of BBRL's historical compute protocol.
    """
    if not isinstance(manifest, dict):
        raise TypeError("manifest must be a JSON object")
    mode=manifest.get("comparison_mode")
    errors=[]; warnings=[]; required=["comparison_mode", "n_mdps", "simulations_per_mdp",
        "same_mdp_panel_for_all_methods", "time_protocol", "algorithm_selection_protocol",
        "primary_estimand", "source_revision", "source_archive_sha256", "supplement_status"]
    missing=[k for k in required if k not in manifest or manifest[k] in (None, "", [])]
    if missing: errors.append("missing required fields: "+", ".join(missing))
    if mode not in {"historical_bbrl", "aether_budget_matched"}:
        errors.append("comparison_mode must be historical_bbrl or aether_budget_matched")
    n=manifest.get("n_mdps")
    if not isinstance(n,int) or isinstance(n,bool) or n < 2:
        errors.append("n_mdps must be an integer >= 2")
    s=manifest.get("simulations_per_mdp")
    if not isinstance(s,int) or isinstance(s,bool) or s < 1:
        errors.append("simulations_per_mdp must be an integer >= 1")
    if manifest.get("same_mdp_panel_for_all_methods") is not True:
        errors.append("paired comparison requires the exact same sampled MDP panel for all methods")
    timep=manifest.get("time_protocol")
    if mode == "historical_bbrl":
        if s != 1: errors.append("historical_bbrl requires one simulation per MDP, as in the documented CLI")
        if timep != "retrospective_offline_and_online_measurement":
            errors.append("historical_bbrl must use retrospective offline/online time characterization")
        if manifest.get("agent_side_hard_budget") not in (None, False):
            errors.append("historical BBRL does not give agents an explicit computation budget")
    elif mode == "aether_budget_matched":
        if timep != "prospective_matched_resource_budget":
            errors.append("aether_budget_matched must declare prospective matched-resource budgeting")
        if not manifest.get("agent_side_hard_budget"):
            errors.append("AETHER budget-matched mode requires an explicit enforced agent-side budget")
        warnings.append("This is a prospective AETHER protocol extension, not a faithful reproduction of BBRL's historical time protocol.")
    selection=manifest.get("algorithm_selection_protocol")
    if selection == "select_best_on_confirmatory_panel":
        errors.append("selecting the best configuration on the confirmatory panel reuses evaluation data; separate tuning and confirmatory MDP panels")
    elif selection == "predeclared_grid_selected_on_tuning_panel":
        if not manifest.get("independent_confirmatory_panel"):
            errors.append("configuration selection requires an independent confirmatory MDP panel")
    elif selection != "single_frozen_configuration":
        errors.append("algorithm_selection_protocol must be single_frozen_configuration, predeclared_grid_selected_on_tuning_panel, or explicitly nonconfirmatory")
    if manifest.get("inferential_unit") not in (None, "mdp"):
        errors.append("the article's documented one-simulation-per-MDP design supports MDP as the independent unit")
    if manifest.get("equivalence_claim") is True and not manifest.get("equivalence_margin"):
        errors.append("non-significance in a difference test does not establish equivalence; specify a justified equivalence margin and equivalence procedure")
    if manifest.get("source_revision") in (None, "", "unresolved") or manifest.get("source_archive_sha256") in (None, "", "unavailable"):
        warnings.append("Native source revision/archive is unresolved; no native conformance claim is admissible.")
    if manifest.get("supplement_status") != "S2_S3_BYTES_VERIFIED" :
        warnings.append("Exact S2/S3 supplement bytes are not verified; distribution and paired-test details remain source-incomplete.")
    return {"schema":SCHEMA,"admission":"BLOCKED" if errors else "PROTOCOL_DECLARED_NOT_SOURCE_CONFORMANT",
        "errors":errors,"warnings":warnings,"paper_facts":PAPER_FACTS,
        "manifest_sha256":_canonical_digest(manifest),
        "interpretation":"This audit checks protocol declarations only. It does not establish source acquisition, native build, native parity, or experimental gate passage."}


def protocol_comparison_matrix():
    return {
      "historical_bbrl":{"unit":"one trajectory per sampled MDP","time":"offline plus per-trajectory online time measured; retrospective constraints/frontier","agent_budget":"none","parameter_selection":"parameter grid; best average performer under constraints","claim_boundary":"reproduce paper's protocol only after source and supplement conformance"},
      "aether_budget_matched":{"unit":"same paired MDP panel; trajectory replication separately declared","time":"enforced wall-clock/compute budgets with phase-aware measurement","agent_budget":"explicit and enforced","parameter_selection":"tuning panel then frozen configuration on independent confirmatory panel","claim_boundary":"prospective AETHER extension; must not be described as exact historical BBRL reproduction"}}


def make_source_evidence_record():
    return {"schema":SCHEMA,"paper_doi":PAPER_DOI,"s2_doi":S2_DOI,"s3_doi":S3_DOI,
      "source_supported_facts":PAPER_FACTS,
      "article_text_verified":True,"s2_pdf_bytes_verified":False,"s3_pdf_bytes_verified":False,
      "immutable_native_commit_verified":False,"native_source_archive_sha256":None,
      "native_build":False,"native_execution":False,"native_parity":False,
      "evidence_note":"Article text states one simulation per MDP in the experiment CLI, stores offline and per-trajectory computation times, and explicitly says no computation budget is given to agents; time is analyzed afterwards. It also describes a parameter grid and selecting the best average-performing agent under constraints before paired sampled Z testing. Exact supplement bytes and native source revision remain unverified."}
