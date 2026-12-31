from aether_v6.bmps_dp_resource_probe_v663 import run_probe


def test_probe_is_small_and_reports_limits():
    result = run_probe(arms_values=(2, 3), horizons=(3, 4))
    assert len(result["cases"]) == 4
    assert all(row["visited_cached_states"] > 0 for row in result["cases"])
    assert all(row["elapsed_seconds"] >= 0 for row in result["cases"])
    assert "small horizons do not establish feasibility at horizon 25" in result["limitations"]
