#!/usr/bin/env python3
"""Inventory build metadata in a local BBRL source snapshot."""
import argparse, json
from aether_v6.bayes_rl_bbrl_build_recon_v789 import audit_build_system
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('source_root'); p.add_argument('--output',default='.')
a=p.parse_args()
print(json.dumps(audit_build_system(a.source_root,a.output),indent=2))
