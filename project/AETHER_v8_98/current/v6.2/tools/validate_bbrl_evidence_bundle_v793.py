import argparse,json
from pathlib import Path
from aether_v6.bayes_rl_bbrl_evidence_bundle_v793 import validate_evidence_bundle
p=argparse.ArgumentParser(); [p.add_argument("--"+k,required=True) for k in ("acquisition","ingestion","audit","recon","preflight","admission")]; p.add_argument("--output",required=True); a=p.parse_args()
r=validate_evidence_bundle(vars(a) | {"output":None}); o=Path(a.output); o.parent.mkdir(parents=True,exist_ok=True); o.write_text(json.dumps(r,indent=2,sort_keys=True)+"\n"); print(json.dumps({"valid":r["valid"],"blockers":len(r["blockers"]),"output":str(o)})); raise SystemExit(0 if r["valid"] else 2)
