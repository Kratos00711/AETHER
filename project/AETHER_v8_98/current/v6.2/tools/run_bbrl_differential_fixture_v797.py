import argparse,json
from aether_v6.bayes_rl_bbrl_differential_v797 import compare_records
p=argparse.ArgumentParser(); p.add_argument("reference_json"); p.add_argument("candidate_json"); p.add_argument("--output",required=True); a=p.parse_args(); x=json.load(open(a.reference_json)); y=json.load(open(a.candidate_json)); r=compare_records(x,y); open(a.output,"w").write(json.dumps(r,indent=2)+"\n")
