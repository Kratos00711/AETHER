#!/usr/bin/env python3
import argparse,json
from pathlib import Path
from aether_v6.bayes_rl_bbrl_paired_analysis_v803 import align_paired_records,paired_bootstrap_interval
p=argparse.ArgumentParser(); p.add_argument("reference",type=Path); p.add_argument("candidate",type=Path); p.add_argument("output",type=Path); p.add_argument("--metric",default="policy_value"); p.add_argument("--resamples",type=int,default=10000); a=p.parse_args()
x=align_paired_records(json.loads(a.reference.read_text()),json.loads(a.candidate.read_text()),metric=a.metric); x["summary"]=paired_bootstrap_interval(x,resamples=a.resamples); a.output.write_text(json.dumps(x,indent=2,sort_keys=True)+"\n"); print(json.dumps({"pairs":x["n_pairs"],"mean_delta":x["summary"]["mean_delta"],"interval":x["summary"]["percentile_interval"]}))
