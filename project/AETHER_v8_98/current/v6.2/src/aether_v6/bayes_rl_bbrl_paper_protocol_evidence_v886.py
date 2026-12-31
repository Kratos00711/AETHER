"""Paper-grounded BBRL protocol and benchmark inventory (v8.86).

All literal benchmark facts in this module are transcribed from the PLOS ONE
article HTML. This is not source-code evidence and does not imply that BBRL's
native implementation was obtained or executed.
"""
from __future__ import annotations

from copy import deepcopy
from typing import Any

SCHEMA = "aether.bbrl.paper_protocol_evidence.v886"
ARTICLE_DOI = "10.1371/journal.pone.0157088"
ARTICLE_URL = "https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0157088"

# Values are literal article-rendered grids where the HTML text exposes them.
# The SBOSS delta rendering contains an OCR/HTML extraction ambiguity, retained
# explicitly rather than silently normalized.
ALGORITHM_INVENTORY: dict[str, dict[str, Any]] = {
    "Random": {"role": "uniform random action baseline", "parameters": {}, "tested_values": {}},
    "EpsilonGreedy": {
        "role": "approximate current MDP, recompute Q, random action with epsilon otherwise greedy",
        "parameters": {"epsilon": {"tested_values": [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]}},
    },
    "Softmax": {
        "role": "approximate current MDP, select actions with probabilities proportional to Q",
        "parameters": {"tau": {"tested_values": [0.05, 0.10, 0.20, 0.33, 0.50, 1.0, 2.0, 3.0, 5.0, 25.0]}},
    },
    "OPPS_DS": {
        "role": "UCB1 over discrete exploration/exploitation strategies; each arm evaluation is one trajectory on a sampled MDP",
        "parameters": {
            "beta": {"meaning": "total UCB1 draws", "tested_values": [50, 500, 1250, 2500, 5000, 10000, 100000, 1000000]},
            "strategy_space_complexity_n": {"tested_values_rendered": False, "note": "formula is image-rendered in article HTML; value not text-recoverable"},
        },
    },
    "BAMCP": {
        "role": "UCT-style planning in belief-augmented MDP with sparse sampling",
        "parameters": {
            "K": {"meaning": "nodes created at each time step", "tested_values": [1, 500, 1250, 2500, 5000, 10000, 25000]},
            "depth": {"meaning": "tree depth from root", "tested_values": [15, 25, 50]},
        },
    },
    "BFS3": {
        "role": "FSSS-style forward search in belief-augmented MDP; sampled model, lower/upper bounds prune search",
        "parameters": {
            "K": {"meaning": "nodes developed at each time step", "tested_values": [1, 500, 1250, 2500, 5000, 10000]},
            "C": {"meaning": "tree branching factor", "tested_values": [2, 5, 10, 15]},
            "depth": {"meaning": "maximum tree depth", "tested_values": [15, 25, 50]},
        },
    },
    "SBOSS": {
        "role": "Dirichlet-based uncertainty bounds; adaptive posterior model sampling and resampling; merged MDP",
        "parameters": {
            "epsilon": {"meaning": "controls number of sampled models dynamically", "tested_values": [1.0, 1e-1, 1e-2, 1e-3, 1e-4, 1e-5, 1e-6]},
            "delta": {
                "meaning": "resampling frequency control",
                "source_rendering": "9, 7, 5, 3, 1, 1e-1, 1e-2, 1e-3 n 1e-4, 1e-5, 1e-6",
                "unambiguous_prefix": [9, 7, 5, 3, 1, 1e-1, 1e-2],
                "ambiguous_rendered_segment": "1e-3 n 1e-4",
                "unambiguous_suffix": [1e-5, 1e-6],
                "normalized_full_grid": None,
            },
        },
    },
    "BEB": {
        "role": "mean posterior MDP with exploration bonus based on transition visit counts",
        "parameters": {"beta": {"meaning": "exploration bonus", "tested_values": [0.25, 0.5, 1, 1.5, 2, 2.5, 3, 4, 8, 16]}},
    },
}

BENCHMARKS = {
    "GC": {"name": "Generalised Chain", "states": 5, "actions": 3, "topology": "start at state 1; traverse states 2–4 to high-reward state 5; actions can advance or reset to state 1"},
    "GDL": {"name": "Generalised Double-Loop", "states": 9, "actions": 2, "topology": "two five-state loops cross at state 1; one is a low-reward trap; other yields higher reward; transitions may reset to state 1"},
    "Grid": {"name": "Grid", "states": 25, "actions": 4, "topology": "5x5 corner-to-opposite-corner goal; four directional actions; movement can fail; reaching goal returns to start with reward"},
}

PAPER_PROTOCOL = {
    "mdp_distribution_family": "Flat Dirichlet Multinomial (FDM)",
    "unknown_mdp_component": "transition matrix only; reward function fixed within a distribution",
    "experiment_definition": ["prior distribution", "test distribution"],
    "accurate_case": "test distribution fully known and matched to prior",
    "inaccurate_case": "test distribution differs; uniform FDM prior with every transition observed once (theta all ones)",
    "n_simulations_per_mdp": 1,
    "trajectory_horizon": "T selected so truncation approximation error is bounded by epsilon=0.01",
    "time_metrics": ["offline computation time", "empirical average online computation time", "combined offline/online constraints"],
    "run_thread_count": 1,
    "per_decision_timing": "paper says precise single-decision timing is often impossible; records computation time per trajectory",
    "agent_budget_passed_to_algorithm": False,
    "selection_under_time_constraints": ["discard agents violating time bounds", "select best average-performance agent per algorithm", "form set not significantly different using paired sampled Z-test at 95% confidence"],
    "parameter_search": "all combinations of reasonable tested parameter values were evaluated; no arbitrary optimization algorithm selected for tuning",
}

EVIDENCE_BOUNDARIES = {
    "article_html_inspected": True,
    "s1_pdf_bytes_retrieved": False,
    "s2_pdf_bytes_retrieved": False,
    "s3_pdf_bytes_retrieved": False,
    "bbrl_source_archive_retrieved": False,
    "bbrl_cpp_source_inspected": False,
    "native_build_performed": False,
    "native_algorithm_parity_established": False,
    "confirmatory_experiments_authorized": False,
    "research_gates_changed": False,
}


def build_record() -> dict[str, Any]:
    return {
        "schema": SCHEMA,
        "article": {"doi": ARTICLE_DOI, "url": ARTICLE_URL, "published": "2016-06-15"},
        "algorithm_inventory": deepcopy(ALGORITHM_INVENTORY),
        "benchmarks": deepcopy(BENCHMARKS),
        "paper_protocol": deepcopy(PAPER_PROTOCOL),
        "evidence_boundaries": dict(EVIDENCE_BOUNDARIES),
        "aether_interpretation": {
            "is_model_inference": True,
            "recommendations": [
                "Treat BBRL's full Cartesian parameter grids as historical reproduction targets, not as AETHER matched-budget tuning results.",
                "Retain algorithm-specific native parameter semantics; equal numeric values do not imply equal computation.",
                "Report both performance and offline/online resource profiles; BBRL itself records per-trajectory rather than exact per-decision timing.",
                "For AETHER prospective comparisons, preregister tuning and evaluation separation and independently enforce matched information, computation, and wall-clock budgets.",
                "Do not infer source-level defaults or implementation parity from the paper's parameter descriptions.",
            ],
        },
    }


def validate_record(record: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(record, dict) or record.get("schema") != SCHEMA:
        raise ValueError("invalid v8.86 paper evidence schema")
    if record.get("article", {}).get("doi") != ARTICLE_DOI:
        raise ValueError("article DOI mismatch")
    inventory = record.get("algorithm_inventory")
    if not isinstance(inventory, dict) or set(inventory) != set(ALGORITHM_INVENTORY):
        raise ValueError("algorithm inventory must contain exactly the eight paper entries (seven methods plus Random baseline)")
    for method, spec in ALGORITHM_INVENTORY.items():
        if inventory.get(method) != spec:
            raise ValueError(f"paper-literal parameter inventory altered: {method}")
    if record.get("benchmarks") != BENCHMARKS:
        raise ValueError("benchmark descriptions/dimensions altered")
    if record.get("paper_protocol") != PAPER_PROTOCOL:
        raise ValueError("historical paper protocol altered")
    bounds = record.get("evidence_boundaries")
    if not isinstance(bounds, dict):
        raise ValueError("evidence boundaries missing")
    for key in ("s1_pdf_bytes_retrieved", "s2_pdf_bytes_retrieved", "s3_pdf_bytes_retrieved",
                "bbrl_source_archive_retrieved", "bbrl_cpp_source_inspected", "native_build_performed",
                "native_algorithm_parity_established", "confirmatory_experiments_authorized", "research_gates_changed"):
        if bounds.get(key) is not False:
            raise ValueError(f"unsupported evidence or authorization claim: {key}")
    interp = record.get("aether_interpretation")
    if not isinstance(interp, dict) or interp.get("is_model_inference") is not True:
        raise ValueError("AETHER recommendations must remain labeled as interpretation")
    return {"valid": True, "paper_method_entries": len(inventory), "non_random_methods": len(inventory) - 1, "benchmarks": len(BENCHMARKS),
            "source_code_verified": False, "supplements_verified": False,
            "native_parity_established": False, "research_gates_changed": False}
