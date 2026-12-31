import json, subprocess, pytest
from aether_v6.bayes_rl_bbrl_native_runner_v794 import run_native_pipeline
from aether_v6.bayes_rl_bbrl_native_admission_v791 import tree_digest
def setup(tmp):
    src=tmp/"src"; src.mkdir(); (src/"CMakeLists.txt").write_text("cmake_minimum_required(VERSION 3.15)\nproject(fixture NONE)\n")
    adm=tmp/"admission.json"; adm.write_text(json.dumps({"admitted_for_manual_configure_review":True,"blockers":[],"source_identity":{"tree_snapshot":tree_digest(src)}})); return src,adm
def test_plan_only_never_runs_commands(tmp_path):
    src,adm=setup(tmp_path); calls=[]
    r=run_native_pipeline(adm,source_root=src,build_dir=tmp_path/"build",runner=lambda *a,**k:calls.append(a))
    assert r["status"]=="plan_only" and not calls and not r["executed"]
def test_execution_requires_second_acknowledgement(tmp_path):
    src,adm=setup(tmp_path)
    with pytest.raises(PermissionError): run_native_pipeline(adm,source_root=src,build_dir=tmp_path/"build",execute=True)
def test_blocked_admission_refuses_execution(tmp_path):
    src,adm=setup(tmp_path); adm.write_text(json.dumps({"admitted_for_manual_configure_review":False,"blockers":["missing source"],"source_identity":{"tree_snapshot":tree_digest(src)}}))
    with pytest.raises(ValueError): run_native_pipeline(adm,source_root=src,build_dir=tmp_path/"build",execute=True,allow_source_code_execution=True)
def test_successful_pipeline_is_not_parity(tmp_path):
    src,adm=setup(tmp_path); calls=[]
    class CP: returncode=0; stdout="ok"; stderr=""
    def fake(argv,**kw): calls.append((argv,kw)); return CP()
    r=run_native_pipeline(adm,source_root=src,build_dir=tmp_path/"build",execute=True,allow_source_code_execution=True,runner=fake)
    assert r["native_buildability_established"] and not r["native_algorithm_parity_established"]
    assert len(calls)==3 and all(x[1]["shell"] is False for x in calls)
def test_timeout_stops_pipeline(tmp_path):
    src,adm=setup(tmp_path); calls=[]
    def fake(argv,**kw): calls.append(argv); raise subprocess.TimeoutExpired(argv,1)
    r=run_native_pipeline(adm,source_root=src,build_dir=tmp_path/"build",execute=True,allow_source_code_execution=True,runner=fake)
    assert r["status"]=="failed" and len(calls)==1 and r["stages"][0]["timed_out"]

def test_source_mutation_after_admission_is_rejected(tmp_path):
    src,adm=setup(tmp_path)
    (src/"changed.cpp").write_text("int mutated;\n")
    with pytest.raises(ValueError,match="fingerprint"):
        run_native_pipeline(adm,source_root=src,build_dir=tmp_path/"build",execute=True,allow_source_code_execution=True)
