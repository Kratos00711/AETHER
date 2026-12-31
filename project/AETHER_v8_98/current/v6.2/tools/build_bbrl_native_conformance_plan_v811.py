import argparse, json
from pathlib import Path
from aether_v6.bayes_rl_bbrl_native_conformance_v811 import build_native_conformance_plan

def main():
    p=argparse.ArgumentParser(description="Build a blocked-by-default native conformance plan")
    p.add_argument("--source-audit",required=True)
    p.add_argument("--parser-evidence")
    p.add_argument("--output",required=True)
    a=p.parse_args()
    source=json.loads(Path(a.source_audit).read_text())
    evidence=json.loads(Path(a.parser_evidence).read_text()) if a.parser_evidence else None
    report=build_native_conformance_plan(source_audit=source,parser_source_evidence=evidence)
    Path(a.output).write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print(json.dumps(report,indent=2))
if __name__=="__main__": main()
