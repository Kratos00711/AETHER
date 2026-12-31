"""Deterministic case-set and run-manifest utilities; fixtures are not empirical evidence."""
from __future__ import annotations
import hashlib,json
from pathlib import Path
SCHEMA="aether.bbrl.reproducibility_manifest.v800"
METHODS=("BEB-KN","SBOSS","BFS3/FSSS")
def canonical_case_set(cases: list[dict]) -> dict:
    if not isinstance(cases,list) or not cases: raise ValueError("cases must be a nonempty list")
    seen=set(); normalized=[]
    for c in cases:
        if not isinstance(c,dict): raise TypeError("each case must be an object")
        method=c.get("method"); seed=c.get("seed"); cid=c.get("case_id"); budget=c.get("budget")
        if method not in METHODS or not isinstance(seed,int) or isinstance(seed,bool) or seed<0 or not isinstance(cid,str) or not cid.strip() or not isinstance(budget,int) or isinstance(budget,bool) or budget<=0:
            raise ValueError("case requires supported method, nonnegative integer seed, case_id and positive integer budget")
        key=(method,seed,cid,budget)
        if key in seen: raise ValueError("duplicate case identity")
        seen.add(key); normalized.append({"method":method,"seed":seed,"case_id":cid,"budget":budget})
    normalized.sort(key=lambda x:(x["method"],x["seed"],x["case_id"],x["budget"]))
    raw=json.dumps(normalized,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
    return {"schema":"aether.bbrl.case_set.v800","cases":normalized,"case_count":len(normalized),"sha256":hashlib.sha256(raw).hexdigest()}

def build_run_manifest(*,case_set:dict,reference_digest:str,native_digest:str|None,toolchain:dict,environment:dict) -> dict:
    if case_set.get("schema")!="aether.bbrl.case_set.v800": raise ValueError("invalid case set")
    for name,digest in (("reference_digest",reference_digest),("native_digest",native_digest)):
        if digest is not None and (len(digest)!=64 or any(c not in "0123456789abcdef" for c in digest)): raise ValueError(f"{name} must be lowercase SHA-256 or null")
    if not isinstance(toolchain,dict) or not isinstance(environment,dict): raise TypeError("toolchain and environment must be objects")
    native_available=native_digest is not None
    return {"schema":SCHEMA,"case_set_sha256":case_set["sha256"],"case_count":case_set["case_count"],
      "reference_digest":reference_digest,"native_digest":native_digest,"toolchain":toolchain,"environment":environment,
      "native_available":native_available,"execution_status":"not_run","evidence_class":"fixture_or_plan_only",
      "native_parity_established":False}
