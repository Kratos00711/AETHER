"""Paired, seed-aligned development analysis; no confirmatory claims implied."""
from __future__ import annotations
import hashlib,json,math,random,statistics,math as _math
SCHEMA="aether.bbrl.paired_analysis.v803"
KEY=("case_id","seed","budget")
def _finite(x,n):
    if isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x): raise ValueError(f"{n} must be finite")

def align_paired_records(reference:list[dict],candidate:list[dict],*,metric:str="policy_value") -> dict:
    if not reference or not candidate: raise ValueError("both record sets must be nonempty")
    def index(rows,label):
        out={}
        for r in rows:
            if not isinstance(r,dict): raise TypeError(f"{label} rows must be objects")
            k=tuple(r.get(x) for x in KEY)
            if any(v is None for v in k): raise ValueError(f"{label} missing pairing key")
            if k in out: raise ValueError(f"duplicate {label} pairing key")
            _finite(r.get(metric),metric); out[k]=r[metric]
        return out
    a=index(reference,"reference"); b=index(candidate,"candidate")
    if set(a)!=set(b): raise ValueError("unpaired case/seed/budget identities")
    rows=[]
    for k in sorted(a,key=lambda z:(str(z[0]),z[1],z[2])):
        rows.append({"case_id":k[0],"seed":k[1],"budget":k[2],"reference":a[k],"candidate":b[k],"delta":b[k]-a[k]})
    raw=json.dumps(rows,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
    return {"schema":SCHEMA,"metric":metric,"n_pairs":len(rows),"pairs":rows,"pair_set_sha256":hashlib.sha256(raw).hexdigest()}

def paired_bootstrap_interval(paired:dict,*,resamples:int=10000,confidence:float=0.95,seed:int=20261205) -> dict:
    rows=paired.get("pairs") if isinstance(paired,dict) else None
    if not rows: raise ValueError("paired analysis must contain pairs")
    if not isinstance(resamples,int) or isinstance(resamples,bool) or not 100<=resamples<=1_000_000: raise ValueError("resamples must be 100..1000000")
    if not 0<confidence<1: raise ValueError("confidence must be in (0,1)")
    vals=[float(r["delta"]) for r in rows]
    for x in vals: _finite(x,"delta")
    rng=random.Random(seed); means=[]; n=len(vals)
    for _ in range(resamples): means.append(sum(vals[rng.randrange(n)] for _ in range(n))/n)
    means.sort(); alpha=(1-confidence)/2
    lo=means[min(resamples-1,max(0,int(math.floor(alpha*resamples))))]
    hi=means[min(resamples-1,max(0,int(math.floor((1-alpha)*resamples))))]
    return {"schema":SCHEMA,"n_pairs":n,"mean_delta":statistics.fmean(vals),"median_delta":statistics.median(vals),"sample_sd_delta":statistics.stdev(vals) if n>1 else 0.0,"confidence":confidence,"bootstrap_resamples":resamples,"bootstrap_seed":seed,"percentile_interval":[lo,hi],"interpretation":"paired_development_interval_not_confirmatory_evidence"}


def paired_sign_test(paired:dict) -> dict:
    """Exact two-sided sign test on non-tied paired deltas; descriptive only."""
    rows=paired.get("pairs") if isinstance(paired,dict) else None
    if not rows: raise ValueError("paired analysis must contain pairs")
    wins=sum(1 for r in rows if r["delta"]>0)
    losses=sum(1 for r in rows if r["delta"]<0)
    ties=len(rows)-wins-losses
    n=wins+losses
    if n==0: p_value=1.0
    else:
        tail=sum(_math.comb(n,k) for k in range(min(wins,losses)+1))/(2**n)
        p_value=min(1.0,2.0*tail)
    return {"n_pairs":len(rows),"wins":wins,"losses":losses,"ties":ties,"non_tied_pairs":n,"candidate_win_fraction_non_tied":wins/n if n else None,"exact_two_sided_sign_test_p":p_value,"interpretation":"descriptive_development_test_not_confirmatory_inference"}
