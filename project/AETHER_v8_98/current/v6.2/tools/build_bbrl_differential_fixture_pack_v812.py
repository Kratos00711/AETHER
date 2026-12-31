import argparse, json
from pathlib import Path
from aether_v6.bayes_rl_bbrl_differential_fixtures_v812 import build_differential_fixture_pack, write_fixture_pack

def main():
    p=argparse.ArgumentParser(description="Build a synthetic BBRL native-vs-reference fixture pack")
    p.add_argument("--output",required=True); p.add_argument("--run-id",default="bbrl-native-conformance-v812")
    p.add_argument("--seed",type=int,default=20261205); p.add_argument("--budget",type=int,default=64)
    a=p.parse_args()
    pack=build_differential_fixture_pack(run_id=a.run_id,seed=a.seed,budget=a.budget)
    write_fixture_pack(pack,a.output)
    print(json.dumps({"output":a.output,"fixture_sha256":pack["fixture_sha256"],"case_count":pack["case_count"],"provenance_class":"fixture_only"},indent=2))
if __name__=="__main__": main()
