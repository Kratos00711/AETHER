"""Cross-document audit of BBRL benchmark protocol (v8.20)."""
from .bayes_rl_bbrl_paper_model_v817 import build_paper_model_contract
from .bayes_rl_bbrl_estimator_protocol_v818 import build_estimator_protocol
from .bayes_rl_bbrl_timing_semantics_v819 import build_timing_contract
SCHEMA="aether.bbrl.protocol_audit.v820"
def build_protocol_audit():
 model=build_paper_model_contract(); timing=build_timing_contract(); est=build_estimator_protocol(10,100,0.95,1.0)
 return {"schema":SCHEMA,"source":model["source"],"components":{"model":model["schema"],"estimator":est["schema"],"timing":timing["schema"]},
  "consistent_points":["prior and test distributions are distributions over MDPs, not individual transition matrices","offline training uses the prior; evaluation MDPs are drawn from the test distribution","accurate and inaccurate prior are defined by equality or inequality of those distributions","finite-sample protocol samples N MDPs and one trajectory per MDP","offline and online time are separate quantities","paper analyzes elapsed time after parameterized agents run; it does not provide one common hard compute budget"],
  "implementation_decisions_not_to_make_without_more_evidence":["do not flatten transition weights into a native file format by guessing row order","do not treat number of sampled MDPs as number of independent trajectories within one MDP","do not label post-hoc runtime filtering as an enforced compute budget","do not report a 95% interval until exact estimator and assumptions are verified against typeset paper/S3","do not equate AETHER phase-aware resource counters with historical BBRL timer outputs"],
  "source_access":{"paper_accessible":True,"upstream_cpp_source_acquired":False,"commit_sha":None,"native_build_performed":False,"native_execution_performed":False,"parity_established":False},
  "open_items":["inspect S2 distribution supplement for exact complete GC/GDL/Grid parameters","inspect S3 paired sampled Z-test details before implementing significance tests","obtain commit-pinned BBRL C++ source and verify parser/serialization semantics","compare documented workflow with native --help and source implementation"],
  "research_gate_effect":"none; all existing gate statuses remain unchanged"}
