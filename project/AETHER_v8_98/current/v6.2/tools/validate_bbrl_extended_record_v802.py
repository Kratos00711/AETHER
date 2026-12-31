#!/usr/bin/env python3
import argparse,json
from pathlib import Path
from aether_v6.bayes_rl_bbrl_semantic_contract_v802 import validate_extended_record
p=argparse.ArgumentParser(); p.add_argument("record",type=Path); a=p.parse_args(); result=validate_extended_record(json.loads(a.record.read_text())); print(json.dumps(result,indent=2))
