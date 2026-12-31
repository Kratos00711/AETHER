import argparse, json
from pathlib import Path
from aether_v6.bayes_rl_bbrl_source_license_audit_v810 import audit_bbrl_source_v810, write_audit

def main():
    p=argparse.ArgumentParser(description="Audit a commit-pinned BBRL source tree")
    p.add_argument("source_root",nargs="?")
    p.add_argument("--output",required=True)
    a=p.parse_args()
    report=audit_bbrl_source_v810(a.source_root)
    write_audit(report,a.output)
    print(json.dumps(report,indent=2))
if __name__=="__main__": main()
