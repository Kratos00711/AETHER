#!/usr/bin/env python3
import argparse,json
from pathlib import Path
from aether_v6.bayes_rl_bbrl_appendix_b_v821 import build_benchmark_contract
p=argparse.ArgumentParser(); p.add_argument('--output',type=Path); a=p.parse_args(); s=json.dumps(build_benchmark_contract(),indent=2,sort_keys=True)
if a.output: a.output.parent.mkdir(parents=True,exist_ok=True); a.output.write_text(s+'\n')
else: print(s)
