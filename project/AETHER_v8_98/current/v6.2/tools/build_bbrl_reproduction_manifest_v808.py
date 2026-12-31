#!/usr/bin/env python3
import argparse,json
from pathlib import Path
from aether_v6.bayes_rl_reproduction_package_v808 import build_manifest,verify_manifest
p=argparse.ArgumentParser(); p.add_argument("spec",type=Path); p.add_argument("artifact_root",type=Path); p.add_argument("output",type=Path); a=p.parse_args()
s=json.loads(a.spec.read_text()); m=build_manifest(**s); verification=verify_manifest(m,a.artifact_root); a.output.write_text(json.dumps(m,indent=2,sort_keys=True)+"\n"); print(json.dumps(verification))
