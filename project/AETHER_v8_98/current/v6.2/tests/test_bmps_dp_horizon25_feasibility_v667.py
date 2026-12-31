import pytest
from aether_v6.bmps_dp_horizon25_feasibility_v667 import (
    exact_reachable_state_count, build_horizon25_feasibility_report,
)

@pytest.mark.parametrize("arms,expected", [(2, 20475), (3, 593775), (4, 10518300), (5, 131128140)])
def test_horizon25_exact_state_counts(arms, expected):
    assert exact_reachable_state_count(arms, 24) == expected

@pytest.mark.parametrize("arms,computations", [(0, 2), (True, 2), (2, -1), (2, True)])
def test_state_count_rejects_invalid_inputs(arms, computations):
    with pytest.raises(ValueError):
        exact_reachable_state_count(arms, computations)

def test_report_is_non_executing_and_brackets_projection():
    report = build_horizon25_feasibility_report()
    assert report["execution_performed"] is False
    row = report["conditions"][-1]
    assert row["arms"] == 5
    assert row["exact_reachable_count_state_upper_bound"] == 131128140
    assert row["estimated_python_tracemalloc_bytes_at_empirical_rate"] > 20_000_000_000
    assert "not measurements or guarantees" in " ".join(report["limitations"])
