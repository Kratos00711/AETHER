"""Transcription of the BBRL FAQ's 5-state, 3-action GChain example (v8.15).

The arrays preserve the 15 transition-weight rows and 15 reward-mean rows in
the FAQ example. Row-to-(state,action) ordering is not asserted beyond the
listed order. This is a documentation fixture, not a sampled benchmark run.
"""
from __future__ import annotations
import hashlib,json
SCHEMA="aether.bbrl.gchain_documented_fixture.v815"
GC_ROW_PATTERNS=((1,1,0,0,0),(1,0,1,0,0),(1,0,0,1,0),(1,0,0,0,1),(1,0,0,0,1))
REWARD_ROW=(2,0,0,0,10)
def _canonical(x): return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def build_gchain_faq_fixture():
    gc_weights=[list(row) for _action in range(3) for row in GC_ROW_PATTERNS]
    # The FAQ shows the same five reward rows repeated for each of 3 actions.
    rewards=[list(REWARD_ROW) for _ in range(15)]
    ugc_weights=[[1,1,1,1,1] for _ in range(15)]
    obj={"schema":SCHEMA,"n_states":5,"n_actions":3,"initial_state":0,
      "uniform_generalised_chain_prior":{"short_name":"UGC","transition_weights":ugc_weights,"reward_type":"RT_CONSTANT","reward_means":rewards},
      "generalised_chain_test_distribution":{"short_name":"GC","transition_weights":gc_weights,"reward_type":"RT_CONSTANT","reward_means":rewards},
      "documentation_transcription":{"source":"BBRL FAQ (User Guide), complete example, Step 0","source_revision_pinned":False,"row_order":"preserved in the order displayed by the FAQ; semantic indexing not inferred","reward_values":"copied as displayed; no reward normalization applied"},
      "native_execution_performed":False,"benchmark_result":False}
    obj["fixture_sha256"]=hashlib.sha256(_canonical(obj)).hexdigest()
    return obj
def validate_gchain_faq_fixture(obj=None):
    x=obj or build_gchain_faq_fixture(); issues=[]
    for name in ("uniform_generalised_chain_prior","generalised_chain_test_distribution"):
      d=x.get(name,{})
      if len(d.get("transition_weights",[]))!=15: issues.append(name+": expected 15 transition rows")
      if len(d.get("reward_means",[]))!=15: issues.append(name+": expected 15 reward rows")
      for i,row in enumerate(d.get("transition_weights",[])):
        if len(row)!=5 or any((not isinstance(v,(int,float)) or isinstance(v,bool) or v<0) for v in row): issues.append(f"{name}: invalid transition row {i}")
      for i,row in enumerate(d.get("reward_means",[])):
        if len(row)!=5 or any(not isinstance(v,(int,float)) or isinstance(v,bool) for v in row): issues.append(f"{name}: invalid reward row {i}")
    if x.get("generalised_chain_test_distribution",{}).get("transition_weights") != [list(r) for _ in range(3) for r in GC_ROW_PATTERNS]: issues.append("GC transition weights differ from FAQ transcription")
    if x.get("uniform_generalised_chain_prior",{}).get("transition_weights") != [[1,1,1,1,1] for _ in range(15)]: issues.append("UGC weights differ from FAQ transcription")
    return {"valid":not issues,"issues":issues,"state_count":x.get("n_states"),"action_count":x.get("n_actions"),"transition_row_count":15,"reward_row_count":15,"source_revision_pinned":False,"native_execution_performed":False,"benchmark_result":False}
