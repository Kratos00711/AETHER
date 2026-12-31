#!/usr/bin/env python3
import argparse,json
from pathlib import Path
from aether_v6.bayes_rl_bbrl_source_conformance_v826 import checklist
p=argparse.ArgumentParser(); p.add_argument('--output',type=Path); a=p.parse_args(); out=json.dumps(checklist(),indent=2,sort_keys=True)
if a.output: a.output.parent.mkdir(parents=True,exist_ok=True); a.output.write_text(out+'\n')
else: print(out)
