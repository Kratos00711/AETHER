import pytest
from aether_v6.bbrl_native_beb_v904 import validate_beb_parameters, admit_native_beb

def test_accepts_registered_beb_beta():
    assert validate_beb_parameters("BEBAgent", {"beta": 1.0}) == {"agent":"BEBAgent", "beta":1.0}

def test_rejects_wrong_agent():
    with pytest.raises(ValueError): validate_beb_parameters("BFS3Agent", {"beta":1.0})

def test_rejects_missing_beta():
    with pytest.raises(ValueError): validate_beb_parameters("BEBAgent", {})

def test_rejects_extra_parameter():
    with pytest.raises(ValueError): validate_beb_parameters("BEBAgent", {"beta":1.0,"K":1})

@pytest.mark.parametrize("beta", [True, "1.0", None])
def test_rejects_non_numeric_beta(beta):
    with pytest.raises(ValueError): validate_beb_parameters("BEBAgent", {"beta":beta})

@pytest.mark.parametrize("beta", [-0.1, 1000001])
def test_rejects_out_of_range_beta(beta):
    with pytest.raises(ValueError): validate_beb_parameters("BEBAgent", {"beta":beta})

def fixture(tmp_path):
    paths={}
    for name in ("binary", "agent", "result", "experiment"):
        p=tmp_path/name; p.write_bytes((name+" evidence").encode()); paths[name]=p
    parsed={"mdp_count":30,"rlist_count":30,"next_mdp":30,"reward_lengths":[250]*30,
            "gamma":0.95,"horizon":250,"safe_simulations":True,"trailing_bytes":0}
    stages={"offline":0,"agent_decompression":0,"experiment":0,"result_decompression":0}
    return paths,parsed,stages

def test_admits_complete_valid_smoke(tmp_path):
    paths,parsed,stages=fixture(tmp_path)
    result=admit_native_beb(agent="BEBAgent",params={"beta":1.0},stage_exit_codes=stages,
        parsed=parsed,expected_mdp_count=30,expected_horizon=250,expected_gamma=.95,artifact_paths=paths)
    assert result["admitted"] is True
    assert result["classification"] == "NATIVE_SINGLE_CONDITION_PLUMBING_SMOKE_ONLY"

def test_rejects_nonzero_stage(tmp_path):
    paths,parsed,stages=fixture(tmp_path); stages["experiment"]=1
    result=admit_native_beb(agent="BEBAgent",params={"beta":1.0},stage_exit_codes=stages,
        parsed=parsed,expected_mdp_count=30,expected_horizon=250,expected_gamma=.95,artifact_paths=paths)
    assert not result["admitted"]

def test_rejects_incomplete_stage_ledger(tmp_path):
    paths,parsed,stages=fixture(tmp_path); stages.pop("offline")
    with pytest.raises(ValueError): admit_native_beb(agent="BEBAgent",params={"beta":1.0},stage_exit_codes=stages,
        parsed=parsed,expected_mdp_count=30,expected_horizon=250,expected_gamma=.95,artifact_paths=paths)

@pytest.mark.parametrize("field,value", [("mdp_count",29),("rlist_count",29),("next_mdp",29),
    ("reward_lengths",[249]*30),("gamma",0.9),("horizon",249),("safe_simulations",False),("trailing_bytes",1)])
def test_rejects_structural_mismatch(tmp_path,field,value):
    paths,parsed,stages=fixture(tmp_path); parsed[field]=value
    result=admit_native_beb(agent="BEBAgent",params={"beta":1.0},stage_exit_codes=stages,
        parsed=parsed,expected_mdp_count=30,expected_horizon=250,expected_gamma=.95,artifact_paths=paths)
    assert not result["admitted"]

def test_rejects_missing_artifact(tmp_path):
    paths,parsed,stages=fixture(tmp_path); paths["result"]=tmp_path/"missing"
    result=admit_native_beb(agent="BEBAgent",params={"beta":1.0},stage_exit_codes=stages,
        parsed=parsed,expected_mdp_count=30,expected_horizon=250,expected_gamma=.95,artifact_paths=paths)
    assert not result["admitted"]
