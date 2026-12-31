"""Strict output contract for cross-implementation BBRL comparisons."""
from __future__ import annotations
import math
METHOD_FIELDS={
 "BEB-KN":("value_estimate","policy_value","decision_regret"),
 "SBOSS":("value_estimate","policy_value","posterior_mass_sum","decision_regret"),
 "BFS3/FSSS":("value_estimate","policy_value","decision_regret"),
}
BASE=("schema","method","seed","case_id","budget","action_count","state_count")
SCHEMA="aether.bbrl.semantic_record.v799"

def validate_semantic_record(record: dict, *, posterior_tolerance: float=1e-8) -> dict:
    if not isinstance(record,dict): raise TypeError("record must be an object")
    missing=[k for k in BASE if k not in record]
    if missing: raise ValueError("missing fields: "+", ".join(missing))
    if record["schema"]!=SCHEMA: raise ValueError("unsupported semantic schema")
    method=record["method"]
    if method not in METHOD_FIELDS: raise ValueError("unsupported method")
    if not isinstance(record["case_id"],str) or not record["case_id"].strip(): raise ValueError("case_id must be nonempty")
    for k in ("seed","budget","action_count","state_count"):
        if isinstance(record[k],bool) or not isinstance(record[k],int) or record[k]<0: raise ValueError(f"{k} must be a nonnegative integer")
    if record["budget"]==0 or record["action_count"]==0 or record["state_count"]==0: raise ValueError("budget, action_count and state_count must be positive")
    for k in METHOD_FIELDS[method]:
        v=record.get(k)
        if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v): raise ValueError(f"{k} must be finite numeric")
    if "posterior_mass_sum" in record:
        x=record["posterior_mass_sum"]
        if x<0 or abs(x-1.0)>posterior_tolerance: raise ValueError("posterior mass must sum to one within tolerance")
    if "decision_regret" in record and record["decision_regret"] < -1e-12: raise ValueError("decision_regret cannot be negative")
    return {"valid":True,"schema":SCHEMA,"method":method,"required_metrics":list(METHOD_FIELDS[method]),"semantic_validation":"schema_only_not_algorithmic_proof"}
