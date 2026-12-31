import pytest
from aether_v6.bayes_rl_resource_accounting_v806 import validate_budget_spec,classify_resource_use,attach_resource_assessment
@pytest.mark.parametrize("metric",["planning_wall_time_ms","planning_cpu_time_ms"])
def test_valid_budget(metric): assert validate_budget_spec({"primary_metric":metric,"limit":10})["unit"]=="ms"
def test_within_budget(): assert classify_resource_use({"planning_wall_time_ms":9},{"primary_metric":"planning_wall_time_ms","limit":10})["over_budget"] is False
def test_over_budget_posthoc():
    x=classify_resource_use({"planning_wall_time_ms":11},{"primary_metric":"planning_wall_time_ms","limit":10}); assert x["over_budget"] and not x["hard_timeout_enforced"]
def test_cpu_metric(): assert classify_resource_use({"planning_cpu_time_ms":2},{"primary_metric":"planning_cpu_time_ms","limit":3})["budget_status"]=="within_budget_posthoc"
@pytest.mark.parametrize("spec",[{}, {"primary_metric":"simulations","limit":10},{"primary_metric":"planning_wall_time_ms","limit":0},{"primary_metric":"planning_wall_time_ms","limit":float('nan')},{"primary_metric":"planning_wall_time_ms","limit":2,"unit":"seconds"}])
def test_invalid_budget_rejected(spec):
    with pytest.raises((ValueError,TypeError)): validate_budget_spec(spec)
def test_missing_measurement_rejected():
    with pytest.raises(ValueError): classify_resource_use({}, {"primary_metric":"planning_wall_time_ms","limit":10})
def test_attaches_without_mutating():
    r={"planning_wall_time_ms":1}; out=attach_resource_assessment(r,{"primary_metric":"planning_wall_time_ms","limit":2}); assert "resource_assessment" not in r and out["resource_assessment"]["over_budget"] is False
