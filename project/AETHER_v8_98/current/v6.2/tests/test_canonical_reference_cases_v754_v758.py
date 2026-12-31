import math
import numpy as np
import pytest

from aether_v6.canonical_reference_registry_v754 import REGISTRY, validate_registry
from aether_v6.bmps import exact_meta_dp
from aether_v6.bmps_paper_reference_v755 import paper_bernoulli_metalevel_reference
from aether_v6.bandit_baselines import kg_values
from aether_v6.gaussian_kg_reference_v756 import gaussian_kg_indices
from scipy.integrate import quad
from scipy.stats import norm
from aether_v6.ids_high_precision_reference import beta_bernoulli_ids_high_precision
from aether_v6.voc_reference import voc_quadrature_reference
from aether_v6.arena import StatefulSpec
from aether_v6.bamcp import bamcp_search
from aether_v6.bamcp_exact_reference_v749 import exact_bayes_adaptive_arena_reference


def test_registry_is_source_anchored_and_never_promotes_g4():
    assert validate_registry()
    assert REGISTRY["external_review"] == "PENDING_NOT_OBTAINED"
    assert REGISTRY["confirmatory_eligibility"] == "DEVELOPMENT_ONLY"


@pytest.mark.parametrize("cost,computations", [(0.0, 0), (0.01, 2), (0.02, 4), (0.1, 5)])
def test_bmps_paper_bernoulli_metalevel_model_matches_independent_reference(cost, computations):
    # Paper Sec. 4.2: independent Beta(1,1) priors and a mandatory terminal STOP.
    reference = paper_bernoulli_metalevel_reference([1, 1], [1, 1], cost, computations)
    production = exact_meta_dp([1, 1], [1, 1], cost, computations + 1)
    assert production["value"] == pytest.approx(reference["value"], abs=1e-13)
    assert production["max_computations"] == computations


def test_bmps_paper_h25_case_is_reproducible_but_not_paper_aggregate_claim():
    reference = paper_bernoulli_metalevel_reference([1, 1], [1, 1], 0.01, 24)
    production = exact_meta_dp([1, 1], [1, 1], 0.01, 25, max_states=30000)
    assert production["value"] == pytest.approx(reference["value"], abs=1e-13)
    assert reference["states"] > 1000


def test_ids_two_arm_uniform_beta_closed_form_statistics():
    delta, info, vinfo, pstar = beta_bernoulli_ids_high_precision([1, 1], [1, 1], dps=50)
    mi = (2/3) * math.log(4/3) + (1/3) * math.log(2/3)
    np.testing.assert_allclose(pstar, [0.5, 0.5], atol=1e-12)
    np.testing.assert_allclose(delta, [1/6, 1/6], atol=1e-12)
    np.testing.assert_allclose(info, [mi, mi], atol=1e-12)
    np.testing.assert_allclose(vinfo, [1/36, 1/36], atol=1e-12)


def test_beta_bernoulli_kg_uniform_two_arm_predictive_enumeration():
    # Success yields 2/3 on the sampled arm; failure leaves the other arm best at 1/2.
    np.testing.assert_allclose(kg_values([1, 1], [1, 1]), [1/12, 1/12], atol=1e-14)


def test_dynamic_voc_reference_is_model_specific_and_nonnegative_on_toy_case():
    args = ([[0, 1], [2]], [0.05, -0.02, 0.01], [0.30, 0.18, 0.22], 0.12, 0)
    static = voc_quadrature_reference(*args, kind="static", outer_order=96)
    dynamic = voc_quadrature_reference(*args, kind="dynamic", outer_order=96)
    assert static >= -1e-8
    assert dynamic >= -1e-8
    assert np.isfinite(static) and np.isfinite(dynamic)
    # This validates the declared Gaussian-tree model, not a generic published Dynamic VOC.


@pytest.mark.parametrize("case", [
    {"counts": (0., 0., 0., 0.), "mask": 0, "horizon": 3, "seed": 11,
     "priors": ((3., 2.), (2., 3.)), "probe": .03, "invest": .08},
    {"counts": (1., 0., 0., 1.), "mask": 0, "horizon": 3, "seed": 12,
     "priors": ((3., 2.), (2., 3.)), "probe": .03, "invest": .08},
    {"counts": (0., 1., 1., 0.), "mask": 1, "horizon": 3, "seed": 13,
     "priors": ((2., 3.), (3., 2.)), "probe": .04, "invest": .06},
])
def test_bamcp_multiple_tiny_arena_cases_against_independent_exact_oracle(case):
    spec = StatefulSpec("canonical-v758", case["horizon"], case["priors"],
        probe_batch_size=1, probe_cost=case["probe"], invest_cost=case["invest"],
        uninvested_success_reward=.2, invested_success_reward=1.)
    oracle = exact_bayes_adaptive_arena_reference(spec, case["counts"], case["mask"], case["horizon"])
    action, diagnostics = bamcp_search(spec, case["counts"], case["mask"], case["horizon"],
                                      simulations=8000, seed=case["seed"])
    key = (action.kind, action.context)
    assert diagnostics["root_visits"] == 8000
    assert oracle["action_values"][key] >= oracle["value"] - 1e-12
    estimate = diagnostics["root_action_mean_returns"][f"{key[0]}:{key[1]}"]
    assert abs(estimate - oracle["action_values"][key]) < .06


def test_gaussian_kg_reference_matches_direct_normal_expectation_integral():
    means = np.array([0.2, 0.0, -0.1])
    variances = np.array([0.4, 0.7, 0.3])
    noise = 0.2
    got = gaussian_kg_indices(means, variances, noise)
    expected = []
    for i in range(len(means)):
        other = float(np.max(np.delete(means, i)))
        sd = math.sqrt(variances[i] ** 2 / (variances[i] + noise))
        baseline = max(float(means[i]), other)
        val, err = quad(lambda z: max(means[i] + sd*z, other) * norm.pdf(z),
                        -12, 12, epsabs=1e-11, epsrel=1e-11)
        assert err < 1e-8
        expected.append(val - baseline)
    np.testing.assert_allclose(got, expected, atol=2e-9, rtol=0)


def test_v758_review_and_g4_artifacts_remain_pending_and_hash_bound():
    import hashlib, json
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    packet = json.loads((root / "diagnostics/EXTERNAL_COMPARATOR_REVIEW_PACKET_v758.json").read_text())
    eligibility = json.loads((root / "diagnostics/G4_COMPARATOR_ELIGIBILITY_v758.json").read_text())
    assert packet["external_reviewer_obtained"] is False
    assert packet["external_reviewer_contacted"] is False
    assert packet["review_status"] == "PENDING_NOT_OBTAINED"
    assert eligibility["gate_status"] == "OPEN_NOT_PASSED"
    assert eligibility["gate_promotion"] is False
    for item in packet["source_files"]:
        path = root / item["path"]
        assert path.stat().st_size == item["bytes"]
        assert hashlib.sha256(path.read_bytes()).hexdigest() == item["sha256"]
