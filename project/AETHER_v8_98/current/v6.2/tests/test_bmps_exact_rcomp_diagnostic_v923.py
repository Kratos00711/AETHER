import pytest
from aether_v6.bmps import exact_meta_dp
from aether_v6.bmps_rcomp_diagnostic_v923 import evaluate_candidate_gap


def test_exact_reference_uses_horizon_including_mandatory_stop():
    one = exact_meta_dp([1, 1], [1, 1], 0.0, 1)
    two = exact_meta_dp([1, 1], [1, 1], 0.0, 2)
    assert one["max_computations"] == 0
    assert two["max_computations"] == 1
    assert one["value"] == pytest.approx(0.5)
    assert two["value"] >= one["value"]


def test_development_gap_evaluator_is_reproducible_and_scoped():
    kwargs = dict(episodes=8, arms=2, horizon=3, cost=0.03,
                  seed=923, candidate_mc_samples=256,
                  legacy_rng_mode="historical_compatibility")
    a = evaluate_candidate_gap(**kwargs)
    b = evaluate_candidate_gap(**kwargs)
    assert a == b
    assert a["classification"].startswith("development_only")
    assert a["estimand"] == "V_exact_Bayes_adaptive_H_minus_V_candidate_H"
    assert a["task"]["maximum_computations"] == 2
    assert len(a["paired_gap_95pct_t_interval"]) == 2
    assert a["latent_information_access_by_policies"] is False
    assert "No EVPI + R_comp decomposition closure is asserted." in a["limitations"]


@pytest.mark.parametrize("kwargs", [
    {"episodes": 1}, {"arms": 1}, {"horizon": 0}, {"cost": -0.1},
    {"seed": -1}, {"candidate_mc_samples": 10},
])
def test_development_gap_evaluator_rejects_invalid_configuration(kwargs):
    base = dict(episodes=4, arms=2, horizon=2, cost=0.02,
                seed=1, candidate_mc_samples=128,
                legacy_rng_mode="historical_compatibility")
    base.update(kwargs)
    with pytest.raises(ValueError):
        evaluate_candidate_gap(**base)


def test_development_gap_evaluator_accepts_manifest_bound_roles():
    import numpy as np

    class Bindings:
        def __init__(self):
            self.calls = []
            self.handoff_scope = "shared_sqlite_manifest_registry"

        def generator(self, *, root_id, role, purpose):
            self.calls.append((root_id, role, purpose))
            fixture_seed = {"bmps-rcomp-worlds": 1,
                            "bmps-rcomp-potential-outcomes": 2,
                            "bmps-rcomp-exact-policy-call-seeds": 3,
                            "bmps-rcomp-candidate-policy-call-seeds": 4}[purpose]
            return np.random.default_rng(fixture_seed), {
                "root_id": root_id, "role": role, "purpose": purpose,
                "manifest_sha256": "e" * 64,
            }

        def audit_record(self):
            return {"issued_stream_count": len(self.calls)}

        def uint32_seeds(self, *, root_id, role, purpose, count):
            rng, rec = self.generator(root_id=root_id, role=role, purpose=purpose)
            rec = {**rec, "count": count, "registry": "synthetic-test-fixture"}
            return [int(x) for x in rng.integers(0, 2**32, size=count, dtype=np.uint32)], rec

    bindings = Bindings()
    out = evaluate_candidate_gap(
        episodes=8, arms=2, horizon=3, cost=.03, seed=None,
        candidate_mc_samples=128, manifest_rng_bindings=bindings,
        manifest_root_ids={"environment":"env", "potential_outcomes":"pot",
                           "exact_policy":"exact", "candidate_policy":"candidate"},
    )
    assert out["rng_lineage"]["mode"] == "manifest_bound"
    assert out["rng_lineage"]["bindings_audit"]["issued_stream_count"] == 4
    assert len(out["rng_lineage"]["exact_policy_seed_manifest_sha256"]) == 64
    assert len(bindings.calls) == 4


def test_development_gap_evaluator_rejects_implicit_legacy_seed():
    with pytest.raises(ValueError, match="explicit legacy_rng_mode"):
        evaluate_candidate_gap(episodes=8, arms=2, horizon=3, cost=.03,
            seed=923, candidate_mc_samples=128)
