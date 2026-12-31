import json
import pytest

from aether_v6.bayes_rl_reference_baselines_v774 import BFS3Config, DirichletTabularPosterior
from aether_v6.bayes_rl_bfs3_conformance_v784 import BFS3FSSSVmaxVminAgentV784
from aether_v6.bayes_rl_offline_artifact_v784 import (
    OfflineArtifactLifecycleV784, export_offline_artifact, load_offline_artifact,
)


def _one_state_posterior():
    return DirichletTabularPosterior(
        prior=[[[1.0]]], rewards=[[[1.0]]]
    )


def test_bfs3_unseen_child_bounds_use_algorithm_vmax_vmin_constants():
    agent = BFS3FSSSVmaxVminAgentV784(
        _one_state_posterior(), BFS3Config(K=2, C=1, depth=2, gamma=0.5)
    )
    agent.plan(0, seed=3)
    assert agent.last_diagnostics["unseen_child_bounds"] == "global Vmax/Vmin = Rmin/(1-gamma), Rmax/(1-gamma)"
    # Algorithm 8 initializes unseen bounds to Vmax=Vmin=1/(1-.5)=2.
    # Thus the optimistic FSSS estimate remains 2 at this deterministic toy.
    assert agent.last_diagnostics["root_q"] == pytest.approx([2.0])
    assert agent.last_diagnostics["fsss_node_cap_hit_any"] is False


def test_bfs3_vmax_vmin_bounds_do_not_shrink_at_depth_one():
    agent = BFS3FSSSVmaxVminAgentV784(
        _one_state_posterior(), BFS3Config(K=1, C=1, depth=1, gamma=0.5)
    )
    agent.plan(0, seed=9)
    assert agent.last_diagnostics["root_q"] == pytest.approx([2.0])


def test_offline_artifact_roundtrip_and_lifecycle(tmp_path):
    path = tmp_path / "agent.json"
    lifecycle = OfflineArtifactLifecycleV784()
    with pytest.raises(RuntimeError, match="requires a validated"):
        lifecycle.mark_online_started()
    exported = lifecycle.offline_train_export(
        path, artifact_id="smoke-001", algorithm_id="BFS3_REFERENCE",
        payload={"prior": [[[1.0]]], "rewards": [[[0.0]]], "config": {"depth": 2}},
    )
    assert lifecycle.state == "EXPORTED"
    loaded = lifecycle.load_for_online(path, expected_algorithm_id="BFS3_REFERENCE")
    assert lifecycle.state == "LOADED"
    assert loaded.payload_sha256 == exported.payload_sha256
    lifecycle.mark_online_started()
    assert lifecycle.state == "ONLINE_STARTED"


def test_offline_artifact_rejects_corruption_wrong_algorithm_and_nonfinite(tmp_path):
    path = tmp_path / "agent.json"
    export_offline_artifact(path, artifact_id="a", algorithm_id="A", payload={"x": 1.0})
    with pytest.raises(ValueError, match="algorithm_id mismatch"):
        load_offline_artifact(path, expected_algorithm_id="B")
    raw = json.loads(path.read_text())
    raw["payload"]["x"] = 2.0
    path.write_text(json.dumps(raw))
    with pytest.raises(ValueError, match="checksum"):
        load_offline_artifact(path)
    with pytest.raises(ValueError, match="non-finite"):
        export_offline_artifact(path, artifact_id="a", algorithm_id="A", payload={"x": float("nan")})
