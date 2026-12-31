#!/usr/bin/env python3
"""Run the local, offline BBRL source lexical audit."""
import argparse, json
from aether_v6.bayes_rl_bbrl_source_audit_v788 import audit_source_tree

p=argparse.ArgumentParser(description=__doc__)
p.add_argument("source_root", help="local checkout or extracted source archive")
p.add_argument("--output", default=".", help="directory for JSON and Markdown reports")
a=p.parse_args()
print(json.dumps(audit_source_tree(a.source_root, a.output), indent=2))
