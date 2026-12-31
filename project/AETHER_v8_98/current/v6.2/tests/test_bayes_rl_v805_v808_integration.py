import hashlib
from aether_v6.bayes_rl_bbrl_protocol_v801 import build_request
from aether_v6.bayes_rl_reference_adapter_v805 import execute_request
from aether_v6.bayes_rl_resource_accounting_v806 import attach_resource_assessment
from aether_v6.bayes_rl_paired_panel_v807 import analyze_paired_panel
from aether_v6.bayes_rl_reproduction_package_v808 import build_manifest,verify_manifest

def test_full_reference_to_evidence_reproduction_flow(tmp_path):
    case={"method":"BEB-KN","case_id":"toy-1","seed":7,"budget":100,"initial_state":0,"model":{"prior":[[[2,1],[1,2]],[[1,2],[2,1]]],"rewards":[[[1,0],[0,1]],[[0,1],[1,0]]]},"config":{"beta":0.5}}
    identity=[{k:case[k] for k in ("method","case_id","seed","budget")}]; digest=hashlib.sha256(__import__("json").dumps(identity,sort_keys=True,separators=(",", ":")).encode()).hexdigest()
    req=build_request(run_id="integration",case_set_sha256=digest,cases=[case],requested_methods=["BEB-KN"])
    response=execute_request(req); record=attach_resource_assessment(response["records"][0],{"primary_metric":"planning_wall_time_ms","limit":10000})
    assert record["resource_assessment"]["budget_status"]=="within_budget_posthoc"
    ref=[{"case_id":"toy-1","seed":7,"budget":100,"reward":0.5,"time":record["planning_wall_time_ms"]}]
    panel=analyze_paired_panel(ref,ref,metrics={"reward":"higher_is_better","time":"lower_is_better"},resamples=100)
    assert panel["confirmatory_claim"] is False
    artifact=tmp_path/"response.json"; artifact.write_text(__import__('json').dumps(response,sort_keys=True)+"\n")
    manifest=build_manifest(run_id="integration",configuration={"method":"BEB-KN"},case_set={"case_id":"toy-1"},seed_schedule=[7],artifacts={"response.json":hashlib.sha256(artifact.read_bytes()).hexdigest()})
    assert verify_manifest(manifest,tmp_path)["valid"]
