"""Multi-metric paired development analysis and Holm family-wise adjustment."""
from __future__ import annotations
import math
from .bayes_rl_bbrl_paired_analysis_v803 import align_paired_records, paired_bootstrap_interval, paired_sign_test
SCHEMA="aether.bbrl.paired_panel.v807"

def holm_adjust(p_values:dict[str,float])->dict:
    if not isinstance(p_values,dict) or not p_values: raise ValueError("p_values must be nonempty mapping")
    for name,p in p_values.items():
        if not isinstance(name,str) or not name or isinstance(p,bool) or not isinstance(p,(int,float)) or not math.isfinite(p) or not 0<=p<=1: raise ValueError("invalid p-value entry")
    ordered=sorted(p_values,key=lambda k:(p_values[k],k)); m=len(ordered); adjusted={}; running=0.0
    for i,name in enumerate(ordered):
        value=min(1.0,(m-i)*float(p_values[name])); running=max(running,value); adjusted[name]=running
    return {k:adjusted[k] for k in p_values}

def analyze_paired_panel(reference:list[dict],candidate:list[dict],*,metrics:dict[str,str],resamples:int=10000,confidence:float=0.95,seed:int=20261205)->dict:
    if not isinstance(metrics,dict) or not metrics: raise ValueError("metrics must map names to directions")
    if any(direction not in {"higher_is_better","lower_is_better"} for direction in metrics.values()): raise ValueError("invalid metric direction")
    results={}; raw_p={}
    for index,(name,direction) in enumerate(sorted(metrics.items())):
        paired=align_paired_records(reference,candidate,metric=name)
        # Convert all deltas to a consistent positive-is-better orientation.
        if direction=="lower_is_better":
            paired={**paired,"pairs":[{**row,"delta":-row["delta"]} for row in paired["pairs"]]}
        interval=paired_bootstrap_interval(paired,resamples=resamples,confidence=confidence,seed=seed+index)
        sign=paired_sign_test(paired); raw_p[name]=sign["exact_two_sided_sign_test_p"]
        results[name]={"direction":direction,"n_pairs":paired["n_pairs"],"mean_effect_positive_is_better":interval["mean_delta"],"median_effect_positive_is_better":interval["median_delta"],"sample_sd":interval["sample_sd_delta"],"confidence_interval":interval["percentile_interval"],"bootstrap_seed":interval["bootstrap_seed"],"sign_test":sign,"pair_set_sha256":paired["pair_set_sha256"]}
    adjusted=holm_adjust(raw_p)
    for name in results: results[name]["holm_adjusted_p"] = adjusted[name]
    return {"schema":SCHEMA,"metrics":results,"familywise_adjustment":"Holm step-down","interpretation":"paired development analysis; not confirmatory unless separately preregistered and authorized","confirmatory_claim":False}
