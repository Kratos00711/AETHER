#!/usr/bin/env python3
"""Audit an AETHER BBRL reproduction protocol manifest (no experiment execution)."""
import argparse, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"src"))
from aether_v6.bayes_rl_bbrl_protocol_audit_v851 import audit_protocol_manifest

def main():
 p=argparse.ArgumentParser(); p.add_argument("manifest",type=Path); p.add_argument("--output",type=Path,required=True); a=p.parse_args()
 result=audit_protocol_manifest(json.loads(a.manifest.read_text(encoding="utf-8")))
 a.output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n",encoding="utf-8")
 print(json.dumps({"admission":result["admission"],"errors":len(result["errors"]),"warnings":len(result["warnings"]),"output":str(a.output)}))
 return 0 if result["admission"] != "BLOCKED" else 2
if __name__=="__main__": raise SystemExit(main())
