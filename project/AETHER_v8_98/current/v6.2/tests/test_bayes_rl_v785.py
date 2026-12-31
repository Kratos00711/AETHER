import pytest

from aether_v6.bayes_rl_reference_baselines_v774 import BFS3Config, DirichletTabularPosterior
from aether_v6.bayes_rl_bfs3_conformance_v785 import BFS3FSSSExplicitBoundsAgentV785


def posterior(reward=1.0):
    return DirichletTabularPosterior(prior=[[[1.0]]], rewards=[[[reward]]])


def test_explicit_bounds_override_reward_derived_bounds():
    agent = BFS3FSSSExplicitBoundsAgentV785(
        posterior(), BFS3Config(K=2, C=1, depth=2, gamma=0.5), v_min=0.0, v_max=7.0
    )
    agent.plan(0, seed=17)
    assert agent.last_diagnostics["v_min"] == 0.0
    assert agent.last_diagnostics["v_max"] == 7.0
    assert agent.last_diagnostics["unseen_child_bounds"] == "explicit caller-supplied Vmin/Vmax"
    assert agent.last_diagnostics["root_q"] == pytest.approx([2.625])


def test_explicit_bounds_allow_negative_reward_range():
    agent = BFS3FSSSExplicitBoundsAgentV785(
        posterior(-1.0), BFS3Config(K=1, C=1, depth=1, gamma=0.5), v_min=-4.0, v_max=0.0
    )
    agent.plan(0, seed=2)
    assert agent.last_diagnostics["v_min"] == -4.0
    assert agent.last_diagnostics["v_max"] == 0.0


@pytest.mark.parametrize("lo,hi", [(2.0, 1.0), (float("nan"), 1.0), (0.0, float("inf")), (True, 1.0)])
def test_invalid_explicit_bounds_rejected(lo, hi):
    with pytest.raises(ValueError):
        BFS3FSSSExplicitBoundsAgentV785(
            posterior(), BFS3Config(K=1, C=1, depth=1), v_min=lo, v_max=hi
        )
