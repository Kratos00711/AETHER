"""Paper-grounded BBRL model and experiment estimand (v8.17).

This is a formal transcription of the 2016 paper's stated model, not a native
BBRL implementation or a claim about current C++ serialization.
"""
from __future__ import annotations
SCHEMA = "aether.bbrl.paper_model.v817"
PAPER = "https://doi.org/10.1371/journal.pone.0157088"

def build_paper_model_contract():
    return {
      "schema": SCHEMA, "source": PAPER, "source_sections": ["2.1", "2.2", "3.1", "4", "5.2"],
      "mdp": {"tuple": ["X", "U", "f", "rho_M", "p_M0", "gamma"],
        "unknown_component_in_paper_setting": "transition_function_f",
        "transition_probability": "P(x_next | x, u) = f(x, u, x_next)",
        "reward": "r = rho_M(x, u, x_next), deterministic and bounded in [R_min, R_max]",
        "initial_state_distribution": "p_M0", "discount_factor": "gamma"},
      "bayesian_model": {"prior": "distribution over candidate MDPs",
        "posterior_update": "Bayes rule after interaction",
        "test_distribution": "distribution over MDPs used to draw evaluation environments",
        "accurate_prior": "prior distribution equals test distribution",
        "inaccurate_prior": "prior distribution differs from test distribution"},
      "fdm": {"name": "Flat Dirichlet-Multinomial", "paper_parameters": ["state space X", "action space U", "transition-weight vector theta", "reward function rho"],
        "scope_note": "paper-level parameterization only; row ordering and native serialization are not inferred"},
      "estimand": {"description": "expected discounted return of an agent trained offline on the prior, evaluated on MDPs drawn from the test distribution",
        "return": "G_T = sum_{t=0}^{T-1} gamma^t r_t",
        "population_target": "E_{M~test_distribution, trajectory|M, policy}[G]",
        "not_equivalent_to": ["performance on one hand-picked MDP", "performance under an arbitrary fixed transition matrix"]},
      "provenance_class": "primary_paper_formalization",
      "not_established": ["native C++ class layout", "FDM serialized byte format", "exact theta flattening convention", "current repository defaults", "native algorithm parity"]
    }
