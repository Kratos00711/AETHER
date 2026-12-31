#!/usr/bin/env python3
import argparse,json
from pathlib import Path
from aether_v6.bayes_rl_bbrl_confidence_interval_v825 import compare_intervals
p=argparse.ArgumentParser(); p.add_argument('--values',nargs='+',type=float,required=True); p.add_argument('--confidence',type=float,default=.95); p.add_argument('--output',type=Path); a=p.parse_args(); out=json.dumps(compare_intervals(a.values,confidence=a.confidence),indent=2,sort_keys=True)
if a.output: a.output.parent.mkdir(parents=True,exist_ok=True); a.output.write_text(out+'\n')
else: print(out)
