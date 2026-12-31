"""Claim-level evidence ledger from the BBRL paper and archived project wiki (v8.13).

The wiki pages were available through a third-party rendered mirror and search
index, not from a commit-pinned Git checkout. This ledger is documentation
provenance only; it is not source-code evidence or native parity evidence.
"""
from __future__ import annotations
from datetime import date
SCHEMA = "aether.bbrl.documentation_evidence.v813"
PAPER = "https://doi.org/10.1371/journal.pone.0157088"
WIKI_BASE = "https://github-wiki-see.page/m/mcastron/BBRL/wiki/"
SOURCES = {
 "paper": {"url": PAPER, "kind": "peer_reviewed_paper", "access": "search_index_excerpt", "repository_revision_pinned": False},
 "run_experiments": {"url": WIKI_BASE+"Run-experiments", "kind": "project_wiki_mirror", "access": "search_index_excerpt", "repository_revision_pinned": False},
 "faq": {"url": WIKI_BASE+"FAQ-%28User-Guide%29", "kind": "project_wiki_mirror", "access": "search_index_excerpt", "repository_revision_pinned": False},
 "developer": {"url": WIKI_BASE+"Developer-Guide", "kind": "project_wiki_mirror", "access": "search_index_excerpt", "repository_revision_pinned": False},
}
CLAIMS = [
 {"id":"DOC-001","claim":"BBRL is a C++ open-source Bayesian RL library for discrete state/action spaces.","source_keys":["paper"],"evidence_class":"paper_documentation","confidence":"high_for_paper_description","not_established":["current_repository_contents","current_buildability","native_algorithm_parity"]},
 {"id":"DOC-002","claim":"The paper describes Flat Dirichlet-Multinomial distributions parameterized by state space, action space, transition weights and reward function.","source_keys":["paper"],"evidence_class":"paper_documentation","confidence":"high_for_paper_description","not_established":["exact_current_file_format","all_prior_hyperparameters"]},
 {"id":"DOC-003","claim":"The documented classic workflow has offline learning, experiment creation, and experiment execution stages.","source_keys":["run_experiments"],"evidence_class":"wiki_documentation_mirror","confidence":"high_for_documented_workflow","not_established":["native_option_parser_implementation","option_defaults","version_attribution"]},
 {"id":"DOC-004","claim":"The wiki describes transition distributions using Dirichlet weights and reward means; stochastic rewards additionally specify variances and are represented as Gaussian distributions.","source_keys":["run_experiments"],"evidence_class":"wiki_documentation_mirror","confidence":"high_for_documented_workflow","not_established":["serialization_layout","sampling_implementation"]},
 {"id":"DOC-005","claim":"The FAQ lists BAMCP, BFS3, SBOSS and BEB among the implemented agents.","source_keys":["faq"],"evidence_class":"wiki_documentation_mirror","confidence":"high_for_faq_statement","not_established":["class_names_in_cpp","algorithm_defaults","version_specific_availability"]},
 {"id":"DOC-006","claim":"The developer guide says dds::init() must be called before using classes or methods in the dds namespace.","source_keys":["developer"],"evidence_class":"wiki_documentation_mirror","confidence":"high_for_documented_requirement","not_established":["all_global_initialization_requirements"]},
 {"id":"DOC-007","claim":"The developer guide describes separate debug, Valgrind, gprof and release compilation configurations and warns not to activate several modes at once.","source_keys":["developer"],"evidence_class":"wiki_documentation_mirror","confidence":"high_for_documented_guidance","not_established":["current_CMake_target_graph","current_compiler_compatibility"]},
]
def build_documentation_evidence_ledger():
    return {"schema":SCHEMA,"created_utc_date":date.today().isoformat(),"repository":"https://github.com/mcastron/BBRL",
      "source_records":SOURCES,"claims":CLAIMS,"claim_count":len(CLAIMS),
      "source_code_acquired":False,"commit_sha":None,"native_build_performed":False,
      "native_execution_performed":False,"native_parity_established":False,
      "limitations":["wiki evidence is a rendered third-party mirror/search-index excerpt, not a commit-pinned wiki revision",
        "paper and wiki descriptions do not substitute for C++ headers, implementation files or CLI --help output",
        "claims are scoped to what the cited documents state; no hidden defaults or parser semantics are inferred"]}
