import argparse,json
from aether_v6.bayes_rl_bbrl_reproducibility_v800 import canonical_case_set,build_run_manifest
p=argparse.ArgumentParser(); p.add_argument("cases_json"); p.add_argument("--reference-digest",required=True); p.add_argument("--native-digest"); p.add_argument("--output",required=True); a=p.parse_args()
with open(a.cases_json,encoding="utf-8") as f: cases=json.load(f)
cs=canonical_case_set(cases); m=build_run_manifest(case_set=cs,reference_digest=a.reference_digest,native_digest=a.native_digest,toolchain={},environment={})
with open(a.output,"w",encoding="utf-8") as f: json.dump({"case_set":cs,"run_manifest":m},f,indent=2); f.write("\n")
