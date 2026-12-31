"""Per-decision resource accounting with explicit metric scope and budget semantics."""
from __future__ import annotations
import math, time
SCHEMA="aether.bbrl.resource_accounting.v806"
COMMON_METRICS={"planning_wall_time_ms","planning_cpu_time_ms"}

def validate_budget_spec(spec:dict)->dict:
    if not isinstance(spec,dict): raise TypeError("resource_budget must be an object")
    metric=spec.get("primary_metric"); limit=spec.get("limit")
    if metric not in COMMON_METRICS: raise ValueError("primary_metric must be a supported common time metric")
    if isinstance(limit,bool) or not isinstance(limit,(int,float)) or not math.isfinite(limit) or limit<=0: raise ValueError("budget limit must be finite and positive")
    unit=spec.get("unit","ms")
    if unit!="ms": raise ValueError("resource budget unit must be ms")
    return {"primary_metric":metric,"limit":float(limit),"unit":"ms","comparison_scope":"single_planning_decision"}

def classify_resource_use(record:dict,spec:dict)->dict:
    normalized=validate_budget_spec(spec)
    value=record.get(normalized["primary_metric"])
    if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value) or value<0: raise ValueError("measured resource must be finite and nonnegative")
    over=float(value)>normalized["limit"]
    return {"schema":SCHEMA,"primary_metric":normalized["primary_metric"],"measured":float(value),"limit":normalized["limit"],"unit":"ms","over_budget":over,"budget_status":"over_budget_posthoc" if over else "within_budget_posthoc","hard_timeout_enforced":False,"cross_algorithm_native_counter_comparability":"not_assumed"}

def attach_resource_assessment(record:dict,spec:dict)->dict:
    return dict(record,resource_assessment=classify_resource_use(record,spec))
