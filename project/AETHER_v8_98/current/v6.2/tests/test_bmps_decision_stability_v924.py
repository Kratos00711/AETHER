import pytest
import numpy as np
from aether_v6.bmps_decision_stability_v924 import audit_decision_stability


def test_stability_audit_reproducible_and_reports_horizon_invariance():
    kwargs = dict(states=[{"name":"s", "alpha":[1,1], "beta":[1,1]}],
                  costs=(0.01,), horizons=(1,2,4), sample_sizes=(128,),
                  replicates=3, seed=924, legacy_rng_mode="historical_compatibility")
    x = audit_decision_stability(**kwargs)
    y = audit_decision_stability(**kwargs)
    assert x == y
    assert x["classification"].startswith("development_only")
    assert len(x["rows"]) == 3
    assert x["rows"][0]["action_frequencies"]["STOP"] == 1.0
    assert "horizon magnitude does not enter action values" in x["structural_findings"][0]


def test_stability_audit_rejects_invalid_inputs():
    with pytest.raises(ValueError):
        audit_decision_stability(replicates=1)
    with pytest.raises(ValueError):
        audit_decision_stability(horizons=(0,))
    with pytest.raises(ValueError):
        audit_decision_stability(sample_sizes=(32,))


def test_candidate_action_is_identical_for_positive_remaining_horizons_given_same_seed():
    from aether_v6.aether_bmps_adapter_v919 import choose_aether_bmps_action
    alpha, beta = [6, 4], [5, 5]
    decisions = [choose_aether_bmps_action(alpha, beta, 0.01, h,
                                           mc_samples=512, seed=92477)
                 for h in (1, 2, 4, 10)]
    assert len({(d.action, d.rate, d.expected_evpi_reduction) for d in decisions}) == 1
    stop = choose_aether_bmps_action(alpha, beta, 0.01, 0,
                                     mc_samples=512, seed=92477)
    assert stop.action is None


def test_stability_audit_supports_manifest_bound_diagnostic_stream():
    class Bindings:
        def __init__(self):
            self.calls = []
            self.handoff_scope = "shared_sqlite_manifest_registry"

        def generator(self, *, root_id, role, purpose):
            self.calls.append((root_id, role, purpose))
            return np.random.default_rng(991 + len(self.calls)), {
                "root_id": root_id, "role": role, "purpose": purpose,
                "manifest_sha256": "d" * 64,
            }

        def audit_record(self):
            return {"issued_stream_count": len(self.calls)}

        def uint32_seeds(self, *, root_id, role, purpose, count):
            rng, rec = self.generator(root_id=root_id, role=role, purpose=purpose)
            rec = {**rec, "count": count, "registry": "synthetic-test-fixture"}
            return [int(x) for x in rng.integers(0, 2**32, size=count, dtype=np.uint32)], rec

    bindings = Bindings()
    out = audit_decision_stability(
        states=[{"name": "s", "alpha": [1, 1], "beta": [1, 1]}],
        costs=(0.01,), horizons=(2,), sample_sizes=(128,), replicates=2,
        seed=None, manifest_rng_bindings=bindings, diagnostic_root_id="diag",
    )
    assert out["rng_lineage"]["mode"] == "manifest_bound"
    assert out["rng_lineage"]["call_seed_count"] == 2
    assert out["rng_lineage"]["bindings_audit"]["issued_stream_count"] == 1
    assert bindings.calls == [("diag", "diagnostic", "bmps-decision-stability-call-seeds")]
    assert out["rng_lineage"]["handoff_record"]["registry"] == "synthetic-test-fixture"


def test_stability_audit_rejects_implicit_legacy_seed():
    with pytest.raises(ValueError, match="explicit legacy_rng_mode"):
        audit_decision_stability(states=[{"name":"s","alpha":[1,1],"beta":[1,1]}],
            costs=(0.01,), horizons=(1,), sample_sizes=(128,), replicates=2, seed=9)
