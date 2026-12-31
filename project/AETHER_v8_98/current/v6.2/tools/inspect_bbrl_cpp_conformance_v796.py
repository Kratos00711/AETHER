import argparse,json
from aether_v6.bayes_rl_bbrl_cpp_conformance_v796 import inspect_cpp_tree
p=argparse.ArgumentParser(); p.add_argument("source_root"); p.add_argument("--output",required=True); a=p.parse_args(); r=inspect_cpp_tree(a.source_root); open(a.output,"w").write(json.dumps(r,indent=2)+"\n")
