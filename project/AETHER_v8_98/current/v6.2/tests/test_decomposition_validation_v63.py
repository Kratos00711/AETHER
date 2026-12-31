import math
import numpy as np
import pytest

from aether_v6.decomposition import decompose, bounded_reference_error


def test_decompose_accepts_numpy_policy_values():
    result = decompose(10.0, 8.0, np.array([7.0, 7.5]))
    assert result.evpi == 2.0
    assert result.computational_regret == 0.75
    assert result.total_regret == 2.75
    assert abs(result.closure_error) < 1e-12


@pytest.mark.parametrize("values", [[], [float("nan")], [float("inf")], [float("-inf")]])
def test_decompose_rejects_empty_or_nonfinite_policy_values(values):
    with pytest.raises(ValueError):
        decompose(10.0, 8.0, values)


@pytest.mark.parametrize("vpi,vba", [
    (float("nan"), 1.0), (1.0, float("inf")), (float("-inf"), 0.0)
])
def test_decompose_rejects_nonfinite_oracle_values(vpi, vba):
    with pytest.raises(ValueError):
        decompose(vpi, vba, [0.0])


@pytest.mark.parametrize("errors", [
    (float("nan"), 0.0, 0.0), (0.0, float("inf"), 0.0),
    (-1.0, 0.0, 0.0), (0.0, -1.0, 0.0)
])
def test_reference_error_rejects_invalid_bounds(errors):
    with pytest.raises(ValueError):
        bounded_reference_error(*errors)


def test_reference_error_accepts_finite_bounds():
    got = bounded_reference_error(0.1, 0.2, 0.3)
    assert math.isclose(got["evpi_abs_error"], 0.3)
    assert math.isclose(got["rcomp_abs_error"], 0.4)
    assert math.isclose(got["total_abs_error"], 0.5)
