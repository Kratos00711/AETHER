"""Native CLI conformance planning and SBOSS parser regression contract (v8.11).

The SBOSS regression helper tests a contract with sentinel values only. It is
not evidence that the upstream C++ parser was inspected or executed.
"""
from __future__ import annotations
import math
from pathlib import Path

SCHEMA="aether.bbrl.native_conformance_plan.v811"
METHODS={"BEB-KN","SBOSS","BFS3/FSSS"}

def validate_sboss_parser_separation(parsed:dict, *, delta_sentinel:float=0.137,
                                      c_sentinel:float=11.0)->dict:
    for value,name in ((delta_sentinel,"delta_sentinel"),(c_sentinel,"C_sentinel")):
        if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value):
            raise ValueError(f"{name} must be finite numeric")
    if delta_sentinel==c_sentinel:
        raise ValueError("sentinel values must differ to expose cross-wiring")
    if not isinstance(parsed,dict): raise TypeError("parsed options must be an object")
    if parsed.get("delta")!=delta_sentinel or parsed.get("C")!=c_sentinel:
        raise ValueError("SBOSS parser contract failed: --delta and --C must retain independent values")
    return {"valid":True,"fixture_only":True,"delta_value":delta_sentinel,"C_value":c_sentinel,
            "upstream_parser_verified":False,"regression_scope":"contract fixture only"}

def build_native_conformance_plan(*, source_audit:dict|None,
                                  parser_source_evidence:dict|None=None,
                                  requested_methods:list[str]|None=None)->dict:
    methods=requested_methods or sorted(METHODS)
    if not methods or any(m not in METHODS for m in methods):
        raise ValueError("requested_methods must contain supported BBRL methods")
    blockers=[]
    if not isinstance(source_audit,dict) or source_audit.get("source_snapshot_verified") is not True:
        blockers.append("immutable upstream source snapshot unavailable or unverified")
    else:
        if not source_audit.get("license_text_verified"): blockers.append("exact GPL-2.0 license text not verified")
        if not source_audit.get("cmake_graph_available"): blockers.append("CMake build graph unavailable")
        if not source_audit.get("all_three_agent_classes_found"): blockers.append("required agent class declarations not located")
    evidence=parser_source_evidence or {}
    if "SBOSS" in methods:
        if not (isinstance(evidence.get("source_path"),str) and evidence.get("source_path") and
                isinstance(evidence.get("delta_line"),int) and evidence["delta_line"]>0 and
                isinstance(evidence.get("C_line"),int) and evidence["C_line"]>0 and
                evidence.get("source_sha256") and evidence.get("independent_parser_test_passed") is True):
            blockers.append("SBOSS --delta/--C source mapping and independent parser regression evidence missing")
    return {"schema":SCHEMA,"requested_methods":methods,"status":"blocked" if blockers else "ready_for_manual_review",
        "blockers":blockers,"source_commit":source_audit.get("source_commit") if isinstance(source_audit,dict) else None,
        "parser_source_evidence":evidence if evidence else None,
        "execution_authorized":False,"native_execution_performed":False,
        "claims":{"native_cli_conformance":False,"algorithm_parity":False,"research_gate_promotion":False},
        "next_required_review":["inspect the actual source at recorded lines","verify option registration, defaults, types and validation",
          "verify output serialization and timing boundaries","review GPL and dependency notices",
          "only then request explicit source-code execution authorization"]}

def build_native_cli_argv(*, executable:str, method:str, parameters:dict,
                          option_map:dict, source_verified:bool)->list[str]:
    if not source_verified:
        raise PermissionError("CLI mapping requires verified upstream source evidence")
    if method not in METHODS or not executable:
        raise ValueError("invalid executable or method")
    if not isinstance(option_map,dict) or set(parameters)-set(option_map):
        raise ValueError("every parameter requires an explicit audited option mapping")
    argv=[executable,"--method",method]
    for key,value in parameters.items():
        flag=option_map[key]
        if not isinstance(flag,str) or not flag.startswith("--"):
            raise ValueError(f"invalid option mapping for {key}")
        argv.extend([flag,str(value)])
    return argv
