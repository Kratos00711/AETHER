"""Run E3 under amendment 1 using fresh seeds; original E3 roots are retired."""
from __future__ import annotations
import hashlib, json, os, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
sys.path.insert(0,str(ROOT))
from scripts.run_phase9_e3_allocator import run


def main()->None:
    commit=subprocess.run(["git","rev-parse","HEAD"],cwd=ROOT,check=True,capture_output=True,text=True).stdout.strip()
    os.environ["AETHER_GIT_COMMIT"]=commit
    result=run("configs/phase9/amendment_e3",trend_bootstrap_seed=2421043264)
    result["run_id"]="AETHER-P9-E3-ALLOCATOR-AMENDMENT-1-2026-11-29-001"
    result["amendment_id"]="P9-E3-AMENDMENT-1"
    result["commit_hash"]=commit
    result["seed_family_entropy"]=2026112923
    result["seed_manifest_sha256"]=hashlib.sha256((ROOT/"prereg/amendment_E3_v1.json").read_bytes()).hexdigest()
    result["retired_original_e3_seed_roots"]=[1337729046,370685113,724625319,3089538399,4203779620,3580329708]
    result["amendment_reason"]="The initial P9 orchestrator exceeded the 300-second execution limit during E3 and left the original E3 ledger entry started without an output. All original E3 streams are retired; no original E3 seed is replayed. The frozen design/sample sizes are unchanged and use fresh disjoint roots."
    result["source_sha256"]["scripts/run_phase9_e3_amendment.py"]=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    out=ROOT/"results/phase9/E3_ALLOCATOR_CONFIRMATORY_RESULTS_AMENDMENT_1.json"
    out.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"run_id":result["run_id"],"seed_role":result["seed_role"],
        "n_records":len(result["equal_simulation_budget"]["records"]),
        "trend":result["equal_simulation_budget"]["h3_gap_growth"],
        "equal_wallclock_seed_role":result["equal_wallclock"]["seed_role"],
        "output":str(out.relative_to(ROOT))},indent=2))

if __name__=="__main__": main()
