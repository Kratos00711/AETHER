"""Synthetic exact checks for v9.14 formulas against frozen Track B v4 code.

These tests import formula helpers only. They do not execute release scripts,
allocate seeds, simulate roots, or rewrite the historical frozen package.
"""
from __future__ import annotations

import importlib.util
import itertools
import math
import sys
from pathlib import Path


BRANCH = Path(__file__).resolve().parents[1]
WORKSPACE = Path(__file__).resolve().parents[4]
FROZEN_SRC = (
    WORKSPACE / "AETHER_v8_98" / "historical" / "TrackB_release_v4"
    / "frozen_source" / "AETHER_TrackB_Redesign_v4" / "src"
)
V914_ANALYTIC = (
    BRANCH / "publication" / "supplemental_v914_candidate_evidence"
    / "expanded" / "workspace_patch" / "AETHER_v914_workspace_patch"
    / "publication" / "v9_14_release_hardening" / "analytic_trackb.py"
)
sys.path.insert(0, str(FROZEN_SRC))
sys.dont_write_bytecode = True

from aether_v4.allocator import (  # noqa: E402
    AllocationRoot,
    PublicAllocationState,
    dynamic_completed,
    equal_split_completed,
    fixed_prior_completed,
    normalized_return,
    oracle_completed,
)
from aether_v4.model import adaptive_stopping_policy  # noqa: E402


def _load_v914_analytic():
    spec = importlib.util.spec_from_file_location("v914_analytic_candidate", V914_ANALYTIC)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


V914 = _load_v914_analytic()


def test_v914_default_allocation_and_world_returns_match_frozen_v4_exactly():
    stakes = (1.0, 1.1, 0.9, 1.2)
    for screen_positive in itertools.product((False, True), repeat=4):
        public = PublicAllocationState(screen_positive, stakes)
        candidate_sets = V914.allocation_choice_sets(
            screen_positive, 0.99, 0.51, 0.95, stakes, 3, 0.5, 0.5
        )
        frozen_sets = {
            "dynamic": dynamic_completed(public, 10, 0.5),
            "equal_split": equal_split_completed(4, 10),
            "pair_aware_fixed": fixed_prior_completed(public, 10),
        }
        assert {k: tuple(v) for k, v in candidate_sets.items()} == frozen_sets

        for qualities_high in itertools.product((False, True), repeat=4):
            root = AllocationRoot(qualities_high, screen_positive, stakes)
            candidate_oracle = V914._sel(
                [
                    (stakes[i] * 0.5 * V914.bias(0.99 if high else 0.51) ** 2, -i, i)
                    for i, high in enumerate(qualities_high)
                ],
                3,
            )
            frozen_oracle = oracle_completed(root, 10)
            assert tuple(candidate_oracle) == frozen_oracle
            for method, chosen in [*frozen_sets.items(), ("oracle", frozen_oracle)]:
                assert math.isclose(V914._returns(
                    qualities_high, chosen, 0.99, 0.51, stakes
                ), normalized_return(root, chosen), rel_tol=0.0, abs_tol=1e-15)


def test_v914_screen_stopping_decision_matches_frozen_rule_on_cost_grid():
    for cost in (0.0, 0.01, 0.03, 0.05, 0.1, 0.15):
        for positive in (False, True):
            p_high = V914.posterior_high(positive, 0.95, 0.5)
            full = V914.terminal_accuracy(p_high, 0.99, 0.51)
            candidate_continue = (full - 3 * cost) > (0.5 - cost)
            assert candidate_continue == adaptive_stopping_policy(positive, cost)


def test_fixed_prior_baseline_is_public_state_only_and_allocates_complete_pairs():
    """The fixed baseline cannot inspect latent quality and chooses 2-query pairs."""
    stakes = (1.0, 1.1, 0.9, 1.2)
    for positive in itertools.product((False, True), repeat=4):
        public = PublicAllocationState(positive, stakes)
        for budget in range(4, 13):
            selected = fixed_prior_completed(public, budget)
            slots = min(4, max(0, budget - 4) // 2)
            assert len(selected) == slots
            assert len(set(selected)) == slots
            expected = tuple(sorted(range(4), key=lambda i: (-stakes[i], i))[:slots])
            assert selected == expected
            # Vary every latent world while holding the public information fixed.
            for qualities in (tuple(False for _ in stakes), tuple(True for _ in stakes)):
                root = AllocationRoot(qualities, positive, stakes)
                assert fixed_prior_completed(root.public_view(), budget) == selected
