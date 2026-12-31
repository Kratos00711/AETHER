import io, json, zipfile
from aether_v6.bayes_rl_bbrl_acquire_v809 import acquire_bbrl_source_v809
from aether_v6.bayes_rl_bbrl_source_license_audit_v810 import audit_bbrl_source_v810
from aether_v6.bayes_rl_bbrl_native_conformance_v811 import build_native_conformance_plan
from aether_v6.bayes_rl_bbrl_differential_fixtures_v812 import build_differential_fixture_pack, evaluate_fixture_pair

SHA="abcdef0123456789abcdef0123456789abcdef01"
class Resp(io.BytesIO):
    def __init__(self,b,u): super().__init__(b); self.u=u
    def geturl(self): return self.u
    def __enter__(self): return self
    def __exit__(self,*a): self.close()

def test_end_to_end_mocked_source_to_blocked_conformance(tmp_path):
    buff=io.BytesIO()
    with zipfile.ZipFile(buff,"w") as z:
        z.writestr("BBRL/CMakeLists.txt","cmake_minimum_required(VERSION 3.10)\\nproject(BBRL)\\nadd_library(bbrl x.cpp)\\n")
        z.writestr("BBRL/LICENSE.md","GNU GENERAL PUBLIC LICENSE\\nVersion 2, June 1991\\n")
        for name,cls in [("BFS3.cpp","BFS3Agent"),("SBOSS.cpp","SBOSSAgent"),("BEB.cpp","BEBAgent")]:
            z.writestr("BBRL/src/"+name,f"class {cls} {{}};")
    payload=buff.getvalue()
    def opener(req,timeout):
        if "/commits/master" in req.full_url:
            return Resp(json.dumps({"sha":SHA}).encode(),req.full_url)
        if "zipball" in req.full_url:
            return Resp(payload,req.full_url)
        raise AssertionError(req.full_url)
    destination=tmp_path/"upstream"
    acquired=acquire_bbrl_source_v809(destination,opener=opener,retries=0,sleep=lambda _:None)
    assert acquired["source_acquired"]
    audit=audit_bbrl_source_v810(destination)
    assert audit["source_snapshot_verified"]
    assert audit["all_three_agent_classes_found"]
    plan=build_native_conformance_plan(source_audit=audit)
    assert plan["status"]=="blocked"  # source-line/parser regression evidence is still absent
    pack=build_differential_fixture_pack()
    assert pack["request"]["case_count"]==3
    rec={"method":"SBOSS","seed":1,"case_id":"tiny","budget":5,"value_estimate":1.0,
         "policy_value":1.0,"decision_regret":0.0,"selected_action":0,"discount_factor":0.9}
    comparison=evaluate_fixture_pair(rec,rec)
    assert comparison["passed"]
    assert comparison["native_execution_performed"] is False
