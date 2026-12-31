"""Content-addressed evidence ledger with explicit provenance classes."""
from __future__ import annotations
import hashlib,json
SCHEMA="aether.bbrl.evidence_ledger.v804"
ALLOWED={"fixture","development","source_audit","native_smoke","confirmatory"}
def canonical_digest(obj:dict)->str:
    return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
def build_ledger(*,run_manifest:dict,protocol_request:dict|None,semantic_records:list[dict],paired_summary:dict|None,provenance_class:str,source_commit:str|None=None,native_binary_sha256:str|None=None,execution_attestation:dict|None=None)->dict:
    if provenance_class not in ALLOWED: raise ValueError("unsupported provenance_class")
    if not isinstance(run_manifest,dict) or not isinstance(semantic_records,list): raise TypeError("invalid evidence inputs")
    if source_commit is not None and (len(source_commit)!=40 or any(c not in "0123456789abcdef" for c in source_commit)): raise ValueError("source_commit must be a full lowercase commit SHA")
    if native_binary_sha256 is not None and (len(native_binary_sha256)!=64 or any(c not in "0123456789abcdef" for c in native_binary_sha256)): raise ValueError("native_binary_sha256 must be lowercase SHA-256")
    if provenance_class in {"native_smoke","confirmatory"}:
        if source_commit is None or native_binary_sha256 is None: raise ValueError("native evidence requires pinned source commit and binary digest")
        if not isinstance(execution_attestation,dict): raise ValueError("native evidence requires execution attestation")
        if execution_attestation.get("status")!="executed" or execution_attestation.get("returncode")!=0: raise ValueError("execution attestation must prove successful execution")
        if execution_attestation.get("binary_sha256")!=native_binary_sha256: raise ValueError("attested binary digest mismatch")
        out_digest=execution_attestation.get("stdout_sha256")
        if not isinstance(out_digest,str) or len(out_digest)!=64 or any(c not in "0123456789abcdef" for c in out_digest): raise ValueError("attestation requires stdout SHA-256")
        if protocol_request is None or execution_attestation.get("request_sha256")!=protocol_request.get("request_sha256"): raise ValueError("attestation/request identity mismatch")
    if provenance_class=="confirmatory" and paired_summary is None: raise ValueError("confirmatory evidence requires paired summary")
    payload={"schema":SCHEMA,"provenance_class":provenance_class,"run_manifest_sha256":canonical_digest(run_manifest),"protocol_request_sha256":canonical_digest(protocol_request) if protocol_request is not None else None,"semantic_record_count":len(semantic_records),"semantic_records_sha256":canonical_digest({"records":semantic_records}),"paired_summary_sha256":canonical_digest(paired_summary) if paired_summary is not None else None,"source_commit":source_commit,"native_binary_sha256":native_binary_sha256,"execution_attestation_sha256":canonical_digest(execution_attestation) if execution_attestation is not None else None,"claims":{"native_execution_proven":provenance_class in {"native_smoke","confirmatory"} and execution_attestation is not None,"algorithm_parity_proven":False,"research_gate_promotion":False}}
    payload["ledger_sha256"]=canonical_digest(payload)
    return payload

def verify_ledger(ledger:dict)->dict:
    if not isinstance(ledger,dict) or ledger.get("schema")!=SCHEMA: raise ValueError("unsupported ledger")
    claimed=ledger.get("ledger_sha256"); body={k:v for k,v in ledger.items() if k!="ledger_sha256"}
    actual=canonical_digest(body)
    if claimed!=actual: raise ValueError("ledger digest mismatch")
    if ledger.get("claims",{}).get("algorithm_parity_proven") is not False: raise ValueError("parity claim must remain false absent separate proof")
    return {"valid":True,"ledger_sha256":actual,"provenance_class":ledger["provenance_class"],"parity_claimed":False}
