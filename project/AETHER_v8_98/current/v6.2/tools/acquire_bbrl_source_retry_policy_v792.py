"""Acquire pinned BBRL source with bounded retries and safe ingestion."""
import argparse, json, os
from pathlib import Path
from aether_v6.bayes_rl_bbrl_acquire_v792 import acquire_bbrl_source_v792, AcquisitionError
p=argparse.ArgumentParser(description=__doc__)
p.add_argument("destination"); p.add_argument("--branch",default="master")
p.add_argument("--token-env",default="GITHUB_TOKEN"); p.add_argument("--timeout",type=float,default=30.0)
p.add_argument("--retries",type=int,default=3)
a=p.parse_args()
try:
    result=acquire_bbrl_source_v792(a.destination,branch=a.branch,token=os.environ.get(a.token_env),timeout=a.timeout,retries=a.retries)
except AcquisitionError as exc:
    p.exit(2,f"error: {exc}\n")
print(json.dumps(result,indent=2))
