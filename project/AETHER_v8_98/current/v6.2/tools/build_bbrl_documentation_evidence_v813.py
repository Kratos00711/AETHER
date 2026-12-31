import argparse,json
from aether_v6.bayes_rl_bbrl_documentation_evidence_v813 import build_documentation_evidence_ledger
p=argparse.ArgumentParser(); p.add_argument("output"); a=p.parse_args(); x=build_documentation_evidence_ledger(); open(a.output,"w",encoding="utf-8").write(json.dumps(x,indent=2)+"\n"); print(json.dumps({"claim_count":x["claim_count"],"native_parity_established":False}))
