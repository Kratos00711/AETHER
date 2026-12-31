import numpy as np
import pytest

from aether_v6.voc import GaussianBanditTree
from aether_v6.voc_pipeline_v683_v684 import run_voc_comparator_episode


def make_tree():
    return GaussianBanditTree(
        groups=((0, 1), (2, 3)),
        means=(0.1, 0.3, 0.2, 0.4),
        variances=(0.8, 0.7, 0.9, 0.6),
        noise_variance=0.25,
    )


@pytest.mark.parametrize("kind", ["static", "dynamic"])
@pytest.mark.parametrize("stop_rule", ["fixed", "nonpositive_mc"])
def test_voc_pipeline_matches_legacy_episode(kind, stop_rule):
    original = make_tree()
    legacy_tree = make_tree()
    expected = legacy_tree.run(
        2, kind=kind, samples=32, seed=17, stop_rule=stop_rule, score_backend="mc"
    )
    got, assembled = run_voc_comparator_episode(
        original, 2, kind=kind, samples=32, seed=17,
        stop_rule=stop_rule, score_backend="mc",
    )
    assert got == expected
    assert np.array_equal(original.mu, np.asarray((0.1, 0.3, 0.2, 0.4)))
    assert np.array_equal(original.var, np.asarray((0.8, 0.7, 0.9, 0.6)))
    assert assembled.record.method_id == f"voc_{kind}"
    assert assembled.record.native_work_unit == "voc_leaf_computations"
    assert assembled.record.native_work_count == assembled.record.inference_actions
    assert assembled.record.test_episodes is None
    assert assembled.record.end_to_end_wall_seconds > 0


def test_voc_quadrature_all_zero_stop_matches_legacy():
    expected = make_tree().run(
        2, kind="static", seed=23, stop_rule="all_zero",
        score_backend="quadrature", zero_tolerance=1e9,
    )
    got, assembled = run_voc_comparator_episode(
        make_tree(), 2, kind="static", seed=23,
        stop_rule="all_zero", score_backend="quadrature", zero_tolerance=1e9,
    )
    assert got == expected
    assert got["stopped_all_zero"] is True
    assert assembled.record.inference_actions == 4


def test_voc_zero_budget_is_valid_and_records_no_native_work():
    got, assembled = run_voc_comparator_episode(make_tree(), 0, seed=4)
    assert got["computations_used"] == 0
    assert assembled.record.test_episodes is None
    assert assembled.record.native_work_count is None
    assert assembled.record.inference_actions is None


def test_voc_rejects_all_zero_with_mc_backend():
    with pytest.raises(ValueError, match="requires.*quadrature"):
        run_voc_comparator_episode(
            make_tree(), 1, stop_rule="all_zero", score_backend="mc"
        )
