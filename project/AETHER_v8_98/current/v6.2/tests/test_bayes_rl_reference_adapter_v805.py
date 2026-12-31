import pytest
from aether_v6.bayes_rl_reference_adapter_v805 import execute_reference_case, execute_request
from aether_v6.bayes_rl_bbrl_protocol_v801 import build_request

def model():
    return {"prior":[[[2,1],[1,2]],[[1,2],[2,1]]],"rewards":[[[1,0],[0,1]],[[0,1],[1,0]]],"counts":[[[0,0],[0,0]],[[0,0],[0,0]]]}
def case(method,config):
    return {"method":method,"case_id":"c1","seed":4,"budget":100,"initial_state":0,"model":model(),"config":config}
def test_beb_executes_and_labels_scope():
    r=execute_reference_case(case("BEB-KN",{"beta":0.5})); assert 0<=r["selected_action"]<2; assert r["one_step_regret_scope"]=="one_step_posterior_mean_reward_only"; assert r["native_execution"] is False
def test_sboss_executes():
    r=execute_reference_case(case("SBOSS",{"epsilon":0.2,"delta":0.1})); assert r["planner_counters"]["posterior_row_samples"]>0
def test_bfs3_executes():
    r=execute_reference_case(case("BFS3/FSSS",{"K":2,"C":2,"depth":2})); assert r["planner_counters"]["fsss_nodes"]>=0
def test_bad_method_rejected():
    with pytest.raises(ValueError): execute_reference_case(case("BAMCP",{}))
def test_bad_state_rejected():
    c=case("BEB-KN",{"beta":1}); c["initial_state"]=9
    with pytest.raises(ValueError): execute_reference_case(c)
def test_bad_tensor_rejected():
    c=case("BEB-KN",{"beta":1}); c["model"]={"prior":[],"rewards":[]}
    with pytest.raises(ValueError): execute_reference_case(c)
def test_seed_bool_rejected():
    c=case("SBOSS",{"epsilon":0.2,"delta":0.1}); c["seed"]=True
    with pytest.raises(ValueError): execute_reference_case(c)
def test_request_to_reference_response_roundtrip():
    c=case("BEB-KN",{"beta":0.5}); ids=[{"method":"BEB-KN","case_id":"c1","seed":4,"budget":100}]; digest=__import__('hashlib').sha256(__import__('json').dumps(ids,sort_keys=True,separators=(",", ":")).encode()).hexdigest(); q=build_request(run_id="r",case_set_sha256=digest,cases=[c],requested_methods=["BEB-KN"])
    response=execute_request(q); assert response["status"]=="completed" and len(response["records"])==1


def test_request_payload_tamper_rejected():
    c=case("BEB-KN",{"beta":0.5}); ids=[{"method":"BEB-KN","case_id":"c1","seed":4,"budget":100}]; digest=__import__('hashlib').sha256(__import__('json').dumps(ids,sort_keys=True,separators=(",", ":")).encode()).hexdigest(); q=build_request(run_id="r",case_set_sha256=digest,cases=[c],requested_methods=["BEB-KN"])
    q["cases"][0]["config"]["beta"]=9
    with pytest.raises(ValueError): execute_request(q)
