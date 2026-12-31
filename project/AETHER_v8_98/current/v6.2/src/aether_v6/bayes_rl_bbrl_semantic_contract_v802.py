"""Extended, method-aware semantic checks beyond the v7.99 base schema."""
from __future__ import annotations
import math
SCHEMA="aether.bbrl.semantic_extensions.v802"

def _finite_number(x,name):
    if isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x): raise ValueError(f"{name} must be finite numeric")

def validate_extended_record(record:dict, *, tolerance:float=1e-8) -> dict:
    if not isinstance(record,dict): raise TypeError("record must be an object")
    if tolerance<=0 or tolerance>1e-3: raise ValueError("tolerance outside safe range")
    method=record.get("method")
    if method not in {"BEB-KN","SBOSS","BFS3/FSSS"}: raise ValueError("unsupported method")
    for key in ("value_estimate","policy_value","decision_regret"):
        _finite_number(record.get(key),key)
    if record["decision_regret"] < -tolerance: raise ValueError("decision_regret cannot be negative")
    if "discount_factor" in record:
        _finite_number(record["discount_factor"],"discount_factor")
        if not 0 <= record["discount_factor"] < 1: raise ValueError("discount_factor must be in [0,1)")
    if "computation" in record:
        c=record["computation"]
        if not isinstance(c,dict): raise ValueError("computation must be an object")
        for k in ("budget_used","simulations","model_samples","tree_nodes"):
            if k in c and (not isinstance(c[k],int) or isinstance(c[k],bool) or c[k]<0): raise ValueError(f"{k} must be a nonnegative integer")
        if "budget" in record and "budget_used" in c and c["budget_used"]>record["budget"]: raise ValueError("budget_used exceeds declared budget")
    if "action_probabilities" in record:
        probs=record["action_probabilities"]
        if not isinstance(probs,list) or not probs: raise ValueError("action_probabilities must be nonempty list")
        for p in probs: _finite_number(p,"action probability");
        if any(p<0 or p>1 for p in probs) or abs(sum(probs)-1)>tolerance: raise ValueError("action probabilities must form a distribution")
    if method=="SBOSS":
        rows=record.get("posterior_row_sums")
        if rows is not None:
            if not isinstance(rows,list) or not rows: raise ValueError("posterior_row_sums must be nonempty")
            for x in rows: _finite_number(x,"posterior row sum")
            if any(x<0 or abs(x-1)>tolerance for x in rows): raise ValueError("each posterior row must sum to one")
    if method=="BFS3/FSSS" and "lower_value_bound" in record and "upper_value_bound" in record:
        lo=record["lower_value_bound"]; hi=record["upper_value_bound"]
        _finite_number(lo,"lower_value_bound"); _finite_number(hi,"upper_value_bound")
        if lo>hi+tolerance: raise ValueError("lower value bound exceeds upper value bound")
    return {"valid":True,"schema":SCHEMA,"method":method,"checks":["finite_metrics","nonnegative_regret","resource_budget","action_distribution","method_specific_constraints"],"semantic_validation":"stronger_schema_consistency_not_algorithmic_proof"}
