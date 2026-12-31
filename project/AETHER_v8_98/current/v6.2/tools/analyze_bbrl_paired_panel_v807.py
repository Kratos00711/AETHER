#!/usr/bin/env python3
import argparse,json
from pathlib import Path
from aether_v6.bayes_rl_paired_panel_v807 import analyze_paired_panel
p=argparse.ArgumentParser(); p.add_argument("reference",type=Path); p.add_argument("candidate",type=Path); p.add_argument("metrics",type=Path); p.add_argument("output",type=Path); p.add_argument("--resamples",type=int,default=10000); p.add_argument("--seed",type=int,default=20261205); a=p.parse_args()
r=analyze_paired_panel(json.loads(a.reference.read_text()),json.loads(a.candidate.read_text()),metrics=json.loads(a.metrics.read_text()),resamples=a.resamples,seed=a.seed); a.output.write_text(json.dumps(r,indent=2,sort_keys=True)+"\n"); print(json.dumps({"metrics":len(r["metrics"]),"confirmatory_claim":False}))
