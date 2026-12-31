import argparse,json
from aether_v6.bayes_rl_bbrl_endpoint_policy_v795 import build_endpoint_plan
p=argparse.ArgumentParser(); p.add_argument("owner"); p.add_argument("repo"); p.add_argument("commit_sha"); p.add_argument("--output",required=True); a=p.parse_args()
open(a.output,"w").write(json.dumps(build_endpoint_plan(a.owner,a.repo,a.commit_sha),indent=2)+"\n")
