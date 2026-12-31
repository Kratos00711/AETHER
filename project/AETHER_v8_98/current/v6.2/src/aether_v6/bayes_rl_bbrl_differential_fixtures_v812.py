"""Deterministic native-vs-reference fixture pack and evaluator (v8.12).

The pack is a small synthetic protocol fixture. Evaluations are valid only when
both records are supplied; no upstream binary is invoked by this module.
"""
from __future__ import annotations
import hashlib, json, math
from pathlib import Path
from .bayes_rl_bbrl_protocol_v801 import build_request
from .bayes_rl_bbrl_differential_v797 import compare_records
from .bayes_rl_bbrl_semantic_contract_v802 import validate_extended_record

SCHEMA="aether.bbrl.differential_fixture_pack.v812"
METHODS=("BEB-KN","SBOSS","BFS3/FSSS")

def _canonical(value)->bytes:
    return json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()

def build_differential_fixture_pack(*, run_id:str="bbrl-native-conformance-v812",
                                    seed:int=20261205,budget:int=64)->dict:
    if not isinstance(seed,int) or isinstance(seed,bool) or seed<0: raise ValueError("seed must be nonnegative integer")
    if not isinstance(budget,int) or isinstance(budget,bool) or budget<=0: raise ValueError("budget must be positive integer")
    model={
      "state_count":2,"action_count":2,"successor_count":2,
      "initial_state":0,"discount_factor":0.9,
      "transition_probabilities":[[[0.8,0.2],[0.3,0.7]],[[0.6,0.4],[0.1,0.9]]],
      "rewards":[[1.0,0.0],[0.0,1.0]],
      "prior_concentration":[[[1.0,1.0],[1.0,1.0]],[[1.0,1.0],[1.0,1.0]]],
      "fixture_note":"synthetic two-state tabular contract; not a published benchmark instance"
    }
    cases=[]
    for method in METHODS:
        cases.append({"method":method,"seed":seed,"case_id":"tiny-tabular-two-state-v1",
                      "budget":budget,"fixture":model})
    normalized=[{"method":c["method"],"seed":c["seed"],"case_id":c["case_id"],"budget":c["budget"]}
                for c in cases]
    normalized.sort(key=lambda x:(x["method"],x["seed"],x["case_id"],x["budget"]))
    case_digest=hashlib.sha256(_canonical(normalized)).hexdigest()
    request=build_request(run_id=run_id,case_set_sha256=case_digest,cases=cases,
                          requested_methods=list(METHODS),
                          metadata={"fixture_pack_schema":SCHEMA,"provenance_class":"fixture_only"})
    return {"schema":SCHEMA,"request":request,"fixture_sha256":hashlib.sha256(_canonical(model)).hexdigest(),
        "fixture_model":model,"case_count":len(cases),"methods":list(METHODS),
        "provenance_class":"fixture_only","native_execution_performed":False,
        "native_parity_established":False}

def evaluate_fixture_pair(reference:dict,native:dict,*,atol:float=1e-9,rtol:float=1e-7)->dict:
    if not isinstance(reference,dict) or not isinstance(native,dict): raise TypeError("reference and native records must be objects")
    validate_extended_record(reference)
    validate_extended_record(native)
    compared=compare_records(reference,native,atol=atol,rtol=rtol)
    action_equal=reference.get("selected_action")==native.get("selected_action")
    if reference.get("selected_action") is None or native.get("selected_action") is None:
        action_equal=False
    return {"schema":SCHEMA,"identity":compared["identity"],
        "metric_comparison":compared,"selected_action_equal":action_equal,
        "passed":bool(compared["passed"] and action_equal),
        "provenance_class":"fixture_only","native_execution_performed":False,
        "native_parity_established":False,
        "interpretation":"synthetic record contract check only; not evidence of upstream execution or scientific equivalence"}

def write_fixture_pack(pack:dict,path:str|Path)->None:
    Path(path).write_text(json.dumps(pack,indent=2,sort_keys=True)+"\n",encoding="utf-8")
