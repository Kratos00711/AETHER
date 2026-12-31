import numpy as np
import pytest

from aether_v6.bmps_protocol import run_bmps_multi_paper_protocol


def test_protocol_uses_disjoint_train_selection_test_partitions(monkeypatch):
    calls = []
    def fake_episode(seed, weights, **kwargs):
        calls.append((seed, tuple(weights)))
        # Deterministic score varying with the policy weights and seed.
        return (float(weights[0] + 0.01 * (seed % 7)), 0, 0)
    monkeypatch.setattr("aether_v6.bmps_protocol.run_bmps_multi_episode", fake_episode)
    result = run_bmps_multi_paper_protocol(
        arms=2, cost=0.01, legacy_rng_mode="historical_compatibility", seed=91, horizon=4,
        bo_iterations=4, train_episodes=3, selection_top_k=2,
        selection_episodes=5, test_episodes=6, mc_samples=10,
        initial_random=2,
    )
    assert result["classification"] == "development_replication_not_confirmatory"
    assert result["condition"]["max_computations"] == 3
    assert len(result["train"]) == 4
    assert len(result["selection"]) == 2
    assert result["test"]["n"] == 6
    assert result["partition_audit"]["pairwise_disjoint"] is True
    assert len(calls) == 4 * 3 + 2 * 5 + 6


def test_protocol_rejects_invalid_budget():
    with pytest.raises(ValueError):
        run_bmps_multi_paper_protocol(arms=2, cost=.1, legacy_rng_mode="historical_compatibility", seed=1,
                                      bo_iterations=2, selection_top_k=3)


def test_episode_seed_validation():
    from aether_v6.bmps import run_bmps_multi_episode
    with pytest.raises(ValueError):
        run_bmps_multi_episode(-1, (1/3, 1/3, 1/3, 1.0))
    with pytest.raises(ValueError):
        run_bmps_multi_episode(1, (1/3, 1/3, 1/3, 1.0), arms=1)


def test_legacy_rng_requires_explicit_historical_compatibility_opt_in():
    kwargs = dict(arms=2, cost=.01, seed=1, horizon=3, bo_iterations=2,
                  train_episodes=1, selection_top_k=1, selection_episodes=1,
                  test_episodes=1, mc_samples=8, initial_random=2,
                  episode_runner=lambda seed, weights, **kw: (0.0, 0, 0))
    with pytest.raises(ValueError, match="explicit legacy_rng_mode"):
        run_bmps_multi_paper_protocol(**kwargs)
    out = run_bmps_multi_paper_protocol(
        **kwargs, legacy_rng_mode="historical_compatibility")
    assert out["rng_lineage"]["legacy_gp_random_state_rule"] == "root_seed_plus_bo_iteration_index"


def test_protocol_rejects_duplicate_seed_within_partition(monkeypatch):
    def duplicate_seeds(rng, n):
        return [12345] * n
    monkeypatch.setattr("aether_v6.bmps_protocol._episode_seeds", duplicate_seeds)
    with pytest.raises(RuntimeError, match="duplicate episode seed"):
        run_bmps_multi_paper_protocol(
            arms=2, cost=0.01, legacy_rng_mode="historical_compatibility", seed=91, horizon=4,
            bo_iterations=2, train_episodes=2, selection_top_k=1,
            selection_episodes=2, test_episodes=2, mc_samples=8,
            initial_random=2,
        )


def test_protocol_rejects_boolean_integer_parameters():
    with pytest.raises(ValueError, match="bo_iterations"):
        run_bmps_multi_paper_protocol(arms=2, cost=.01, legacy_rng_mode="historical_compatibility", seed=1,
            bo_iterations=True, train_episodes=1, selection_top_k=1,
            selection_episodes=1, test_episodes=1, mc_samples=8,
            initial_random=1)


def test_manifest_bound_protocol_uses_declared_roles_and_seedless_entry():
    class Bindings:
        handoff_scope = "shared_sqlite_manifest_registry"

        def __init__(self):
            self.calls = []

        def generator(self, *, root_id, role, purpose):
            self.calls.append((root_id, role, purpose))
            index = len(self.calls)
            return np.random.default_rng(index), {
                "root_id": root_id, "role": role, "purpose": purpose,
                "manifest_sha256": "a" * 64,
            }

        def uint32_seed(self, *, root_id, role, purpose):
            rng, record = self.generator(root_id=root_id, role=role, purpose=purpose)
            return int(rng.integers(0, 2**32, dtype=np.uint32)), record

        def uint32_seeds(self, *, root_id, role, purpose, count):
            rng, record = self.generator(root_id=root_id, role=role, purpose=purpose)
            return [int(x) for x in rng.integers(0, 2**32, size=count, dtype=np.uint32)], record

        def audit_record(self):
            return {"issued_stream_count": len(self.calls)}

    bindings = Bindings()
    roots = {"optimizer": "opt", "training": "train",
             "selection": "select", "test": "test"}
    out = run_bmps_multi_paper_protocol(
        arms=2, cost=.01, seed=None, horizon=3, bo_iterations=2,
        train_episodes=2, selection_top_k=1, selection_episodes=2,
        test_episodes=2, mc_samples=8, initial_random=1,
        manifest_rng_bindings=bindings, manifest_root_ids=roots,
        episode_runner=lambda seed, weights, **kw: (float(seed % 3), 0, 0),
    )
    assert out["rng_lineage"]["mode"] == "manifest_bound"
    assert out["rng_lineage"]["bindings_audit"]["issued_stream_count"] == 5
    assert len(out["rng_lineage"]["gp_random_states"]) == 1
    assert bindings.calls == [
        ("opt", "optimizer", "bmps-bo-proposals"),
        ("opt", "optimizer", "bmps-gp-optimizer-random-state-0"),
        ("train", "evaluation", "bmps-training-episode-seeds"),
        ("select", "evaluation", "bmps-selection-episode-seeds"),
        ("test", "evaluation", "bmps-test-episode-seeds"),
    ]


def test_manifest_bound_protocol_rejects_legacy_seed_and_missing_roots():
    class Bindings:
        def generator(self, **kwargs):
            return np.random.default_rng(1), {}

    base = dict(arms=2, cost=.01, horizon=3, bo_iterations=2,
                train_episodes=1, selection_top_k=1, selection_episodes=1,
                test_episodes=1, mc_samples=8, initial_random=1,
                manifest_rng_bindings=Bindings())
    with pytest.raises(ValueError, match="seed must be None"):
        run_bmps_multi_paper_protocol(**base, seed=4,
            manifest_root_ids={"optimizer":"o", "training":"r", "selection":"s", "test":"t"})
    with pytest.raises(ValueError, match="manifest_root_ids"):
        run_bmps_multi_paper_protocol(**base, seed=None,
            manifest_root_ids={"optimizer":"o"})


def test_manifest_bound_protocol_rejects_gp_episode_seed_collision():
    class FixedRng:
        def __init__(self, value):
            self.value = value

        def integers(self, low, high, *, size=None, dtype=None):
            if size is None:
                value = self.value
                self.value += 1
                return value
            values = np.arange(self.value, self.value + size, dtype=dtype)
            self.value += size
            return values

        def uniform(self, low, high, size=None):
            if size is None:
                return 0.25
            return np.full(size, 0.25)

    class Bindings:
        handoff_scope = "shared_sqlite_manifest_registry"

        def generator(self, *, root_id, role, purpose):
            value = {"bmps-gp-optimizer-random-state-0": 10,
                     "bmps-training-episode-seeds": 10,
                     "bmps-selection-episode-seeds": 20,
                     "bmps-test-episode-seeds": 30}.get(purpose, 40)
            return FixedRng(value), {"root_id": root_id, "role": role, "purpose": purpose}

        def uint32_seed(self, *, root_id, role, purpose):
            rng, record = self.generator(root_id=root_id, role=role, purpose=purpose)
            return int(rng.integers(0, 2**32, dtype=np.uint32)), record

        def uint32_seeds(self, *, root_id, role, purpose, count):
            rng, record = self.generator(root_id=root_id, role=role, purpose=purpose)
            values = rng.integers(0, 2**32, size=count, dtype=np.uint32)
            return [int(x) for x in values], record

        def audit_record(self):
            return {}

    with pytest.raises(RuntimeError, match="GP optimizer seed collides"):
        run_bmps_multi_paper_protocol(
            arms=2, cost=.01, seed=None, horizon=3, bo_iterations=2,
            train_episodes=2, selection_top_k=1, selection_episodes=2,
            test_episodes=2, mc_samples=8, initial_random=1,
            manifest_rng_bindings=Bindings(),
            manifest_root_ids={"optimizer":"opt", "training":"train",
                               "selection":"select", "test":"test"},
            episode_runner=lambda seed, weights, **kw: (1.0, 0, 0),
        )
