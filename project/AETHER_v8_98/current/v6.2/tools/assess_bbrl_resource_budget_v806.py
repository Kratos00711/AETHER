#!/usr/bin/env python3
import argparse,json
from pathlib import Path
from aether_v6.bayes_rl_resource_accounting_v806 import attach_resource_assessment
p=argparse.ArgumentParser(); p.add_argument("record",type=Path); p.add_argument("budget",type=Path); p.add_argument("output",type=Path); a=p.parse_args()
r=attach_resource_assessment(json.loads(a.record.read_text()),json.loads(a.budget.read_text())); a.output.write_text(json.dumps(r,indent=2,sort_keys=True)+"\n"); print(json.dumps(r["resource_assessment"]))
