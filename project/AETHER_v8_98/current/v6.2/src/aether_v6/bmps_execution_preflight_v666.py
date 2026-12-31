"""Non-executing BMPS protocol and resource-parity preflight (v6.66).

The module makes implementation choices explicit and brackets the paper's
ambiguous 5,000-episode shortlist wording. It never launches experiments.
"""
from __future__ import annotations
from dataclasses import asdict, dataclass
from hashlib import sha256
import json
from typing import Iterable
import numpy as np

SOURCE_COST_RANGE = (1e-4, 1e-1)
SOURCE_ARMS = (2, 3, 4, 5)
SOURCE_HORIZON = 25

@dataclass(frozen=True)
class BMPSBOVariant:
    name: str = "aether_declared_gp_ei_v1"
    gp_kernel: str = "ConstantKernel(1.0)*Matern(nu=2.5)+WhiteKernel(1e-5)"
    normalize_y: bool = True
    optimizer_restarts: int = 1
    acquisition: str = "expected_improvement"
    ei_xi: float = 0.001
    candidate_pool_size: int = 512
    initial_random_points: int = 3
    initial_design: str = "uniform_unit_cube"
    candidate_sampling: str = "uniform_unit_cube_per_iteration"
    simplex_map: str = "stick_breaking"
    posterior_feature_mc_draws: int = 3000
    seed_policy: str = (
        "manifest_mode: role-scoped child streams and transactionally registered uint32 handoffs; "
        "legacy_mode: explicit historical_compatibility opt-in; SeedSequence episode partitions and GP random_state=root_seed_plus_iteration"
    )

    def validate(self):
        if self.name != "aether_declared_gp_ei_v1":
            raise ValueError("unknown BO variant name")
        if self.ei_xi < 0 or not np.isfinite(self.ei_xi):
            raise ValueError("ei_xi must be finite and non-negative")
        for field in ("optimizer_restarts", "candidate_pool_size", "initial_random_points", "posterior_feature_mc_draws"):
            value = getattr(self, field)
            if isinstance(value, bool) or not isinstance(value, int) or value < 1:
                raise ValueError(f"{field} must be a positive integer")
        return self


def proposed_cost_grid(levels: int = 7) -> tuple[float, ...]:
    """Seven-point log grid is a candidate protocol choice, not paper-exact."""
    if isinstance(levels, bool) or not isinstance(levels, int) or levels < 2:
        raise ValueError("levels must be integer >= 2")
    return tuple(float(x) for x in np.geomspace(*SOURCE_COST_RANGE, levels))


def shortlist_budget_scenarios(*, top_k: int = 5, reported_episode_number: int = 5000) -> dict:
    if any(isinstance(x, bool) or not isinstance(x, int) or x < 1 for x in (top_k, reported_episode_number)):
        raise ValueError("top_k and reported_episode_number must be positive integers")
    if reported_episode_number % top_k:
        raise ValueError("pooled-total sensitivity requires equal integer episodes per candidate")
    return {
        "source_wording": "five shortlisted weight vectors evaluated over 5,000 additional episodes",
        "source_interpretation": "ambiguous_per_candidate_vs_pooled_total",
        "variants": {
            "per_candidate": {"episodes_per_candidate": reported_episode_number,
                               "candidate_episode_evaluations_total": top_k * reported_episode_number,
                               "classification": "declared_interpretation_A_not_resolved_source_fact"},
            "pooled_total_equal_allocation": {"episodes_per_candidate": reported_episode_number // top_k,
                                               "candidate_episode_evaluations_total": reported_episode_number,
                                               "classification": "declared_interpretation_B_not_resolved_source_fact"},
        },
        "common_random_numbers": "same selection seed manifest reused across shortlisted candidates within each variant",
    }


def build_bmps_execution_preflight(*, costs: Iterable[float] | None = None,
                                   arms: Iterable[int] = SOURCE_ARMS,
                                   shortlist_mode: str = "both",
                                   bo_variant: BMPSBOVariant | None = None) -> dict:
    arm_values = tuple(int(x) for x in arms)
    if not arm_values or len(set(arm_values)) != len(arm_values) or any(x not in SOURCE_ARMS for x in arm_values):
        raise ValueError("arms must be a unique nonempty subset of 2..5")
    cost_values = tuple(float(x) for x in (costs if costs is not None else proposed_cost_grid()))
    if not cost_values or len(set(cost_values)) != len(cost_values) or tuple(sorted(cost_values)) != cost_values:
        raise ValueError("costs must be nonempty, unique and ascending")
    if any(not np.isfinite(x) or not SOURCE_COST_RANGE[0] <= x <= SOURCE_COST_RANGE[1] for x in cost_values):
        raise ValueError("each cost must lie in the source-reported range")
    if shortlist_mode not in {"both", "per_candidate", "pooled_total_equal_allocation"}:
        raise ValueError("invalid shortlist_mode")
    variant = (bo_variant or BMPSBOVariant()).validate()
    shortlist = shortlist_budget_scenarios()
    selected = shortlist["variants"] if shortlist_mode == "both" else {shortlist_mode: shortlist["variants"][shortlist_mode]}
    conditions = len(arm_values) * len(cost_values)
    scenario_rows = {}
    for name, scenario in selected.items():
        per_condition = 10 * 1000 + scenario["candidate_episode_evaluations_total"] + 2000
        scenario_rows[name] = {
            "selection_episodes_per_candidate": scenario["episodes_per_candidate"],
            "selection_candidate_episode_evaluations_total": scenario["candidate_episode_evaluations_total"],
            "episodes_per_condition": per_condition,
            "conditions": conditions,
            "total_episodes_over_grid": conditions * per_condition,
        }
    required = ["test_episodes", "test_seed_manifest_sha256", "evaluation_world_manifest_sha256",
                "end_to_end_wall_seconds", "cpu_seconds", "peak_rss_bytes"]
    manifest = {
        "version": "v6.66",
        "classification": "non_executing_development_preflight_not_replication_or_preregistration",
        "source_defined": {"arms": list(SOURCE_ARMS), "total_metalevel_actions": SOURCE_HORIZON,
                           "max_computations": SOURCE_HORIZON - 1,
                           "cost_range": list(SOURCE_COST_RANGE), "bo_iterations": 10,
                           "train_episodes_per_iteration": 1000, "shortlist_top_k": 5,
                           "shortlist_episode_wording_number": 5000, "test_episodes_per_condition": 2000,
                           "exact_cost_vector": None,
                           "shortlist_per_candidate_or_pooled": "not_resolved"},
        "declared_implementation_variant": asdict(variant),
        "proposed_costs": {"values": list(cost_values), "status": "candidate_grid_not_source_exact"},
        "shortlist_interpretation_scenarios": shortlist,
        "selected_scenarios": scenario_rows,
        "resource_parity_contract": {
            "same_condition_and_budget_mode": True,
            "same_test_seed_manifest_sha256": True,
            "same_evaluation_world_manifest_sha256": True,
            "same_test_episode_count": True,
            "same_hardware_and_software_fingerprints": True,
            "separate_panels": ["equal_simulation", "equal_wallclock", "joint_cap"],
            "required_measurements": required,
            "no_scalarization_of_unlike_resource_units": True,
        },
        "execution_authorized": False,
        "blocking_reasons": [
            "exact discrete cost vector still requires source evidence or reviewer-approved declared grid",
            "shortlist interpretation remains ambiguous; both variants must be retained as sensitivity protocol or independently resolved",
            "BO settings are a declared AETHER replication variant, not author settings",
            "full horizon-25 exact-DP feasibility and all applicable comparator implementations remain incomplete",
            "resource parity has only synthetic contract tests, not measured method runs",
            "independent review and gate authorization remain outstanding",
        ],
    }
    payload = json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode()
    manifest["manifest_sha256_without_hash_field"] = sha256(payload).hexdigest()
    return manifest
