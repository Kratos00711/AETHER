"""Independent audit of BBRL Appendix B/C using the institutional manuscript (v8.89).

This module does not claim the PLOS S2/S3 supplement PDFs were downloaded. It
reconstructs the Appendix B equations independently and compares them with the
existing Appendix B and development benchmark fixtures.
"""
from __future__ import annotations

from copy import deepcopy
from typing import Any

SCHEMA = "aether.bbrl.orbi_manuscript_reaudit.v889"
MANUSCRIPT_URL = "https://orbi.uliege.be/bitstream/2268/185881/1/BBRL.pdf"
PAPER_DOI = "https://doi.org/10.1371/journal.pone.0157088"


def _zeros(n_states: int, n_actions: int, n_successors: int) -> list[list[list[float]]]:
    return [
        [[0.0 for _ in range(n_successors)] for _ in range(n_actions)]
        for _ in range(n_states)
    ]


def reconstruct_appendix_b_equations() -> dict[str, Any]:
    """Literal equation-to-array transcription, implemented independently of v821/v779."""
    # Appendix B.1: each row is copied from the displayed theta vectors and
    # broadcast over all three actions.
    gc_rows = (
        (1, 1, 0, 0, 0),
        (1, 0, 1, 0, 0),
        (1, 0, 0, 1, 0),
        (1, 0, 0, 0, 1),
        (1, 1, 0, 0, 1),
    )
    gc_theta = [[[float(v) for v in gc_rows[s]] for _ in range(3)] for s in range(5)]
    gc_rewards = _zeros(5, 3, 5)
    for s in range(5):
        for a in range(3):
            gc_rewards[s][a][0] = 2.0
            gc_rewards[s][a][4] = 10.0

    # Appendix B.2: same explicit equation rows, broadcast over two actions.
    gdl_rows = (
        (0, 1, 0, 0, 0, 1, 0, 0, 0),
        (0, 0, 1, 0, 0, 0, 0, 0, 0),
        (0, 0, 0, 1, 0, 0, 0, 0, 0),
        (0, 0, 0, 0, 1, 0, 0, 0, 0),
        (1, 0, 0, 0, 0, 0, 0, 0, 0),
        (1, 0, 0, 0, 0, 0, 1, 0, 0),
        (1, 0, 0, 0, 0, 0, 0, 1, 0),
        (1, 0, 0, 0, 0, 0, 0, 0, 1),
        (1, 0, 0, 0, 0, 0, 0, 0, 0),
    )
    gdl_theta = [[[float(v) for v in gdl_rows[s]] for _ in range(2)] for s in range(9)]
    gdl_rewards = _zeros(9, 2, 9)
    for a in range(2):
        gdl_rewards[4][a][0] = 1.0
        gdl_rewards[8][a][0] = 2.0

    # Appendix B.3: one-based coordinates; tensor indices are zero-based.
    # Every (state, action) starts with a unit self-loop (failed move).
    # A valid non-special adjacent move adds a second unit of Dirichlet weight.
    # The two goal-adjacent moves are replaced with reset-to-(1,1) outcomes.
    grid_theta = _zeros(25, 4, 25)
    grid_rewards = _zeros(25, 4, 25)
    moves = ((-1, 0), (1, 0), (0, -1), (0, 1))  # up, down, left, right
    for row in range(1, 6):
        for col in range(1, 6):
            state = 5 * (row - 1) + (col - 1)
            for action, (dr, dc) in enumerate(moves):
                grid_theta[state][action][state] = 1.0
                special_goal_edge = (row, col, action) in ((4, 5, 1), (5, 4, 3))
                if special_goal_edge:
                    grid_theta[state][action][0] = 1.0
                    grid_rewards[state][action][0] = 10.0
                    continue
                nr, nc = row + dr, col + dc
                if 1 <= nr <= 5 and 1 <= nc <= 5:
                    successor = 5 * (nr - 1) + (nc - 1)
                    grid_theta[state][action][successor] = 1.0

    return {
        "GC": {"theta": gc_theta, "rewards": gc_rewards},
        "GDL": {"theta": gdl_theta, "rewards": gdl_rewards},
        "Grid": {"theta": grid_theta, "rewards": grid_rewards},
    }


def _as_nested_list(values: Any) -> Any:
    if hasattr(values, "tolist"):
        return values.tolist()
    if isinstance(values, (list, tuple)):
        return [_as_nested_list(item) for item in values]
    return values


def _count_mismatches(a: Any, b: Any) -> int:
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return max(len(a), len(b))
        return sum(_count_mismatches(x, y) for x, y in zip(a, b))
    return 0 if a == b else 1


def build_reaudit_record() -> dict[str, Any]:
    """Cross-check Appendix B transcription against v821 and v779 implementations."""
    from .bayes_rl_bbrl_appendix_b_v821 import GC_THETA, GDL_THETA, GRID_THETA
    from .bayes_rl_fdm_benchmarks_v779 import (
        generalised_chain,
        generalised_double_loop,
        grid_distribution,
    )

    expected = reconstruct_appendix_b_equations()
    appendix_fixture = {
        "GC": _as_nested_list(GC_THETA),
        "GDL": _as_nested_list(GDL_THETA),
        "Grid": _as_nested_list(GRID_THETA),
    }
    fdm_objects = {
        "GC": generalised_chain(),
        "GDL": generalised_double_loop(),
        "Grid": grid_distribution(),
    }
    comparison = {}
    for name, benchmark in fdm_objects.items():
        expected_theta = expected[name]["theta"]
        expected_rewards = expected[name]["rewards"]
        fixture_theta = appendix_fixture[name]
        development_theta = _as_nested_list(benchmark.transition_concentrations)
        development_rewards = _as_nested_list(benchmark.rewards)
        comparison[name] = {
            "expected_theta_shape": [len(expected_theta), len(expected_theta[0]), len(expected_theta[0][0])],
            "expected_reward_shape": [len(expected_rewards), len(expected_rewards[0]), len(expected_rewards[0][0])],
            "v821_appendix_theta_mismatch_count": _count_mismatches(expected_theta, fixture_theta),
            "v779_development_theta_mismatch_count": _count_mismatches(expected_theta, development_theta),
            "v779_development_reward_mismatch_count": _count_mismatches(expected_rewards, development_rewards),
            "theta_total_concentration": sum(
                sum(sum(row) for row in actions) for actions in expected_theta
            ),
            "positive_reward_edge_count": sum(
                1 for state in expected_rewards for action in state for reward in action if reward != 0.0
            ),
        }

    return {
        "schema": SCHEMA,
        "source": {
            "title": "Benchmarking for Bayesian Reinforcement Learning",
            "institutional_host": "University of Liège ORBI repository",
            "url": MANUSCRIPT_URL,
            "paper_doi": PAPER_DOI,
            "printed_pages_inspected": [32, 33, 34, 35],
            "appendix_b_pages": [32, 33, 34],
            "appendix_c_pages": [34, 35],
            "browser_pdf_text_and_page_images_inspected": True,
            "raw_pdf_bytes_retrieved_into_workspace": False,
            "raw_pdf_sha256": None,
            "official_plos_s2_s3_pdf_bytes_retrieved": False,
        },
        "appendix_b": {
            "parameter_semantics": "FDM/Dirichlet transition concentration weights, not normalized probabilities",
            "tensor_order": "[state, action, successor]",
            "grid_coordinate_mapping": "n(i,j)=5(i-1)+j (one-based paper labels)",
            "grid_action_order": ["up", "down", "left", "right"],
            "grid_goal_state_25_unreachable": True,
            "grid_goal_adjacent_resets": [
                {"from_coordinate": [4, 5], "action": "down", "to_coordinate": [1, 1], "reward": 10.0},
                {"from_coordinate": [5, 4], "action": "right", "to_coordinate": [1, 1], "reward": 10.0},
            ],
            "cross_source_fixture_discrepancy": {
                "legacy_faq_fixture_v815_gc_state_5_row": [1, 0, 0, 0, 1],
                "author_manuscript_appendix_b_gc_state_5_row": [1, 1, 0, 0, 1],
                "handling": "retain source-specific variants; no overwrite or silent reconciliation",
            },
            "independent_equation_reconstruction": True,
            "comparison": comparison,
        },
        "appendix_c": {
            "same_sampled_mdps_for_both_agents": True,
            "difference_definition": "d_i = R_A(M_i) - R_B(M_i)",
            "mean_difference": "xbar_d = (1/N) sum_i d_i",
            "printed_dispersion_expression": "sbar_d = (1/N) sum_i (xbar_d - d_i)^2",
            "source_labels_printed_expression_as": "standard deviation",
            "printed_expression_is_algebraically_a": "mean squared deviation (variance-like quantity; no square root shown)",
            "source_normal_approximation_condition": "N >= 30",
            "hypotheses": {"H0": "mu_d = 0", "H_alpha": "mu_d > 0"},
            "test_statistic": "Z = xbar_d / (sigma_d / sqrt(N))",
            "published_one_sided_95_percent_cutoff": 1.645,
            "boundary_wording_discrepancy": "Step 3 says Z > Z_alpha; Step 4 decision bullet says Z >= Z_alpha",
            "non_rejection_wording": "not significantly different",
            "equivalence_test_defined": False,
            "directional_test_only": True,
            "implementation_policy": "retain literal formula and separately report dimensionally consistent SD interpretations; never label non-rejection as equivalence",
        },
        "evidence_boundary": {
            "institutional_manuscript_appendices_available_for_inspection": True,
            "official_s2_pdf_bytes_retrieved": False,
            "official_s3_pdf_bytes_retrieved": False,
            "native_bbrl_source_archive_retrieved": False,
            "native_source_admission": "BLOCKED",
            "native_parser_or_algorithm_parity_claimed": False,
            "aether_prospective_protocol_equivalence_claimed": False,
        },
    }


def validate_reaudit_record(record: dict[str, Any]) -> dict[str, Any]:
    expected = build_reaudit_record()
    if record != expected:
        raise ValueError("v8.89 manuscript evidence or cross-checks were altered/overclaimed")
    if record["source"]["raw_pdf_bytes_retrieved_into_workspace"] is not False:
        raise ValueError("institutional PDF bytes were not saved in the workspace")
    if record["source"]["raw_pdf_sha256"] is not None:
        raise ValueError("cannot report a PDF digest without the PDF bytes")
    if record["evidence_boundary"]["native_source_admission"] != "BLOCKED":
        raise ValueError("native BBRL admission cannot be inferred from the manuscript")
    for name, checks in record["appendix_b"]["comparison"].items():
        if any(checks[k] != 0 for k in (
            "v821_appendix_theta_mismatch_count",
            "v779_development_theta_mismatch_count",
            "v779_development_reward_mismatch_count",
        )):
            raise ValueError(f"Appendix B fixture mismatch for {name}")
    return {
        "valid": True,
        "source": "University of Liège ORBI author manuscript",
        "appendix_b_benchmarks_cross_checked": ["GC", "GDL", "Grid"],
        "appendix_b_tensor_and_reward_mismatches": 0,
        "appendix_c_one_sided_test": True,
        "appendix_c_n_ge_30_condition_recorded": True,
        "dispersion_formula_ambiguity_preserved": True,
        "official_s2_s3_bytes_retrieved": False,
        "native_source_admission": "BLOCKED",
        "research_gates_changed": False,
    }
