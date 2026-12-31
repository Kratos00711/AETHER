import math
import pytest
from aether_v6.decomposition import decompose, bounded_reference_error

def test_identity_with_randomized_history_dependent_policy_average():
    # Example population values; policy value already averages environment paths.
    x = decompose(v_perfect_information=10.0, v_bayes_adaptive=8.0,
                  approximate_policy_values=[7.0, 7.5, 8.0, 7.5])
    assert x.evpi == pytest.approx(2.0)
    assert x.computational_regret == pytest.approx(0.5)
    assert x.total_regret == pytest.approx(2.5)
    assert x.closure_error == pytest.approx(0.0)

def test_reference_error_bounds():
    e = bounded_reference_error(.02,.03,.01)
    assert e == {"evpi_abs_error":.05,"rcomp_abs_error":.03,"total_abs_error":.04}

def test_rejects_empty_and_incompatible_negative_components():
    with pytest.raises(ValueError): decompose(1,1,[])
    with pytest.raises(ValueError): decompose(1,2,[1])


def test_rejects_nonfinite_value_inputs():
    for bad in (float("nan"), float("inf"), -float("inf")):
        with pytest.raises(ValueError):
            decompose(10.0, 8.0, [bad])
        with pytest.raises(ValueError):
            decompose(bad, 8.0, [7.0])
        with pytest.raises(ValueError):
            decompose(10.0, bad, [7.0])

def test_rejects_nonfinite_reference_error_bounds():
    for bad in (float("nan"), float("inf"), -1.0):
        with pytest.raises(ValueError):
            bounded_reference_error(bad, 0.1, 0.1)
