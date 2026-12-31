#!/usr/bin/env python3
"""Build a protocol request from a JSON case-set file."""
import argparse,json
from pathlib import Path
from aether_v6.bayes_rl_bbrl_protocol_v801 import build_request
p=argparse.ArgumentParser(); p.add_argument("cases",type=Path); p.add_argument("output",type=Path); p.add_argument("--run-id",required=True); p.add_argument("--case-set-sha256",required=True); p.add_argument("--methods",nargs="+",required=True)
a=p.parse_args(); data=json.loads(a.cases.read_text()); req=build_request(run_id=a.run_id,case_set_sha256=a.case_set_sha256,cases=data["cases"],requested_methods=a.methods,metadata={"source_file":a.cases.name}); a.output.write_text(json.dumps(req,indent=2,sort_keys=True)+"\n")
print(json.dumps({"written":str(a.output),"request_sha256":req["request_sha256"],"case_count":req["case_count"]}))
