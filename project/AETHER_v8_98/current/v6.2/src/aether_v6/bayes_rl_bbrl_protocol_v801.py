"""Versioned, bounded JSON protocol envelope for native BBRL adapters."""
from __future__ import annotations
import hashlib, json
SCHEMA = "aether.bbrl.protocol_envelope.v801"
PROTOCOL_VERSION = 1
MAX_CASES = 10000

def _canonical(obj: dict) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")

def build_request(*, run_id: str, case_set_sha256: str, cases: list[dict], requested_methods: list[str], metadata: dict | None = None) -> dict:
    if not isinstance(run_id,str) or not run_id.strip(): raise ValueError("run_id must be nonempty")
    if not isinstance(case_set_sha256,str) or len(case_set_sha256)!=64 or any(c not in "0123456789abcdef" for c in case_set_sha256): raise ValueError("case_set_sha256 must be lowercase SHA-256")
    if not isinstance(cases,list) or not 1<=len(cases)<=MAX_CASES: raise ValueError("cases must contain 1..10000 items")
    if not isinstance(requested_methods,list) or not requested_methods or len(set(requested_methods))!=len(requested_methods): raise ValueError("requested_methods must be unique and nonempty")
    if any(m not in {"BEB-KN","SBOSS","BFS3/FSSS"} for m in requested_methods): raise ValueError("unsupported requested method")
    for i,c in enumerate(cases):
        if not isinstance(c,dict) or c.get("method") not in requested_methods: raise ValueError(f"case {i} has invalid method")
        if not isinstance(c.get("case_id"),str) or not c["case_id"].strip(): raise ValueError(f"case {i} has invalid case_id")
        if not isinstance(c.get("seed"),int) or isinstance(c.get("seed"),bool) or c["seed"]<0: raise ValueError(f"case {i} has invalid seed")
        if not isinstance(c.get("budget"),int) or isinstance(c.get("budget"),bool) or c["budget"]<=0: raise ValueError(f"case {i} has invalid budget")
    normalized=[{"method":c["method"],"seed":c["seed"],"case_id":c["case_id"],"budget":c["budget"]} for c in cases]
    normalized.sort(key=lambda x:(x["method"],x["seed"],x["case_id"],x["budget"]))
    computed_case_digest=hashlib.sha256(_canonical(normalized)).hexdigest()
    if computed_case_digest!=case_set_sha256: raise ValueError("case_set_sha256 does not match request cases")
    identities=[(c["method"],c["seed"],c["case_id"],c["budget"]) for c in cases]
    if len(set(identities))!=len(identities): raise ValueError("duplicate case identity")
    if metadata is not None and not isinstance(metadata,dict): raise TypeError("metadata must be an object")
    request={"schema":SCHEMA,"protocol_version":PROTOCOL_VERSION,"run_id":run_id,"case_set_sha256":case_set_sha256,"requested_methods":sorted(requested_methods),"case_count":len(cases),"cases":cases,"metadata":metadata or {}}
    request["request_sha256"]=hashlib.sha256(_canonical(request)).hexdigest()
    return request

def validate_response(response: dict, *, request: dict) -> dict:
    if not isinstance(response,dict): raise TypeError("response must be an object")
    required=("schema","protocol_version","run_id","case_set_sha256","request_sha256","status","records")
    missing=[k for k in required if k not in response]
    if missing: raise ValueError("response missing: "+", ".join(missing))
    if response["schema"]!="aether.bbrl.protocol_response.v801" or response["protocol_version"]!=PROTOCOL_VERSION: raise ValueError("unsupported response protocol")
    for k in ("run_id","case_set_sha256","request_sha256"):
        if response[k]!=request[k]: raise ValueError(f"response {k} does not match request")
    if response["status"]!="completed": raise ValueError("native response did not complete successfully")
    if not isinstance(response["records"],list) or len(response["records"])!=request["case_count"]: raise ValueError("response record count mismatch")
    expected={(c["method"],c["seed"],c["case_id"],c["budget"]) for c in request["cases"]}
    observed=[]
    for i,record in enumerate(response["records"]):
        if not isinstance(record,dict): raise ValueError(f"response record {i} must be an object")
        key=(record.get("method"),record.get("seed"),record.get("case_id"),record.get("budget"))
        if key not in expected: raise ValueError(f"response record {i} has unknown identity")
        observed.append(key)
    if len(set(observed))!=len(observed) or set(observed)!=expected: raise ValueError("response identities are duplicated or incomplete")
    return {"valid":True,"record_count":len(response["records"]),"protocol_version":PROTOCOL_VERSION,"response_validation":"transport_and_case_identity_only"}
