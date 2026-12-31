#!/usr/bin/env python3
import argparse,json
from pathlib import Path
from aether_v6.bayes_rl_bbrl_protocol_audit_v827 import build_protocol_audit
p=argparse.ArgumentParser(); p.add_argument('--output',type=Path); a=p.parse_args(); out=json.dumps(build_protocol_audit(),indent=2,sort_keys=True)
if a.output: a.output.parent.mkdir(parents=True,exist_ok=True); a.output.write_text(out+'\n')
else: print(out)
