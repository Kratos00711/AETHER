#!/usr/bin/env python3
"""Run a v8.01 request through the independent Python reference implementations."""
import argparse,json
from pathlib import Path
from aether_v6.bayes_rl_reference_adapter_v805 import execute_request
p=argparse.ArgumentParser(); p.add_argument("request",type=Path); p.add_argument("output",type=Path); a=p.parse_args()
req=json.loads(a.request.read_text()); result=execute_request(req); a.output.write_text(json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+"\n")
print(json.dumps({"status":result["status"],"records":len(result["records"]),"backend":result["execution_backend"]}))
