"""Executable common adapter for the independent tabular BEB/SBOSS/BFS3 references.

This is a Python-reference execution path. It is not the upstream C++ BBRL binary.
"""
from __future__ import annotations
import hashlib, json, math, time
from .bayes_rl_reference_baselines_v774 import (
    DirichletTabularPosterior, BEBConfig, BEBReferenceAgent,
    SBOSSConfig, SBOSSReferenceAgent, BFS3Config, BFS3FSSSReferenceAgent,
)
SCHEMA = "aether.bbrl.reference_execution.v805"
METHODS = {"BEB-KN", "SBOSS", "BFS3/FSSS"}

def _canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()

def _posterior(model):
    if not isinstance(model, dict): raise TypeError("model must be an object")
    required = {"prior", "rewards"}
    if not required.issubset(model): raise ValueError("model requires prior and rewards tensors")
    return DirichletTabularPosterior(model["prior"], model["rewards"], model.get("counts"))

def execute_reference_case(case: dict) -> dict:
    """Execute one planning decision and return operational—not scientific—metrics.

    one_step_oracle_regret is explicitly only a one-step posterior-mean reward
    diagnostic. It is not infinite-horizon policy regret or Bayes regret.
    """
    if not isinstance(case, dict): raise TypeError("case must be an object")
    method=case.get("method")
    if method not in METHODS: raise ValueError("unsupported method")
    seed=case.get("seed")
    if isinstance(seed,bool) or not isinstance(seed,int) or seed<0: raise ValueError("seed must be a nonnegative integer")
    state=case.get("initial_state")
    posterior=_posterior(case.get("model"))
    if isinstance(state,bool) or not isinstance(state,int) or not 0<=state<posterior.n_states: raise ValueError("initial_state out of range")
    cfg=case.get("config", {})
    if not isinstance(cfg,dict): raise TypeError("config must be an object")
    if method=="BEB-KN":
        agent=BEBReferenceAgent(posterior,BEBConfig(**cfg))
    elif method=="SBOSS":
        agent=SBOSSReferenceAgent(posterior,SBOSSConfig(**cfg))
    else:
        agent=BFS3FSSSReferenceAgent(posterior,BFS3Config(**cfg))
    posterior_digest=hashlib.sha256(_canonical({"prior":posterior.prior,"rewards":posterior.rewards,"counts":posterior.counts})).hexdigest()
    cpu0=time.process_time_ns(); wall0=time.perf_counter_ns()
    if method=="BEB-KN": action=agent.plan(state)
    else: action=agent.plan(state,seed=seed)
    wall_ns=time.perf_counter_ns()-wall0; cpu_ns=time.process_time_ns()-cpu0
    expected=[posterior.expected_reward(state,a) for a in range(posterior.n_actions)]
    best=max(expected); chosen=expected[action]
    diagnostics=(agent.last_diagnostics if method=="BEB-KN" else agent.diagnostics if method=="SBOSS" else agent.last_diagnostics)
    counters={}
    if method=="BEB-KN":
        counters={"value_iteration_iterations":int(diagnostics.get("iterations",0))}
    elif method=="SBOSS":
        samples=diagnostics.get("samples_per_state_action",[])
        counters={"posterior_row_samples":sum(sum(row) for row in samples),"value_iteration_iterations":int(diagnostics.get("value_iteration_iterations",0)),"sample_cap_hit":bool(diagnostics.get("sample_cap_hit",False))}
    else:
        counters={"fsss_nodes":int(diagnostics.get("fsss_nodes",0)),"node_cap_hit":bool(diagnostics.get("node_cap_hit",False)),"K":int(diagnostics.get("K",0)),"C":int(diagnostics.get("C",0)),"depth":int(diagnostics.get("depth",0))}
    return {"schema":SCHEMA,"method":method,"case_id":case.get("case_id"),"seed":seed,"budget":case.get("budget"),
        "algorithm_id":getattr(agent,"algorithm_id","unknown"),"selected_action":int(action),
        "one_step_expected_reward":float(chosen),"one_step_best_expected_reward":float(best),
        "one_step_oracle_regret":float(max(0.0,best-chosen)),"one_step_regret_scope":"one_step_posterior_mean_reward_only",
        "planning_wall_time_ms":wall_ns/1e6,"planning_cpu_time_ms":cpu_ns/1e6,
        "planner_counters":counters,"posterior_sha256":posterior_digest,"diagnostics":diagnostics,
        "scientific_policy_regret_established":False,"native_execution":False}

def execute_request(request: dict) -> dict:
    from .bayes_rl_bbrl_protocol_v801 import validate_response
    if not isinstance(request,dict) or request.get("schema")!="aether.bbrl.protocol_envelope.v801": raise ValueError("unsupported request envelope")
    if request.get("protocol_version") != 1 or not isinstance(request.get("cases"),list): raise ValueError("invalid request protocol fields")
    if request.get("case_count") != len(request["cases"]): raise ValueError("request case_count mismatch")
    normalized=[{"method":c.get("method"),"seed":c.get("seed"),"case_id":c.get("case_id"),"budget":c.get("budget")} for c in request["cases"]]
    normalized.sort(key=lambda x:(x["method"],x["seed"],x["case_id"],x["budget"]))
    actual_cases=hashlib.sha256(_canonical(normalized)).hexdigest()
    if actual_cases != request.get("case_set_sha256"): raise ValueError("request case-set digest mismatch")
    body={k:v for k,v in request.items() if k!="request_sha256"}
    if hashlib.sha256(_canonical(body)).hexdigest()!=request.get("request_sha256"): raise ValueError("request envelope digest mismatch")
    records=[execute_reference_case(c) for c in request["cases"]]
    response={"schema":"aether.bbrl.protocol_response.v801","protocol_version":request["protocol_version"],
        "run_id":request["run_id"],"case_set_sha256":request["case_set_sha256"],"request_sha256":request["request_sha256"],
        "status":"completed","records":records,"execution_backend":"python_reference_fixture_or_development"}
    validate_response(response,request=request)
    return response
