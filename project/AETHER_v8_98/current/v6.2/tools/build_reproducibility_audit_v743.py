from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from aether_v6.reproducibility_package_audit_v743 import write_audit
out=ROOT/"diagnostics"/"REPRODUCIBILITY_PACKAGE_AUDIT_v743.json"
result=write_audit(ROOT,out)
print(f"wrote {out.relative_to(ROOT)}; missing_roles={len(result['missing_or_incomplete_roles'])}; gates_unchanged=true")
