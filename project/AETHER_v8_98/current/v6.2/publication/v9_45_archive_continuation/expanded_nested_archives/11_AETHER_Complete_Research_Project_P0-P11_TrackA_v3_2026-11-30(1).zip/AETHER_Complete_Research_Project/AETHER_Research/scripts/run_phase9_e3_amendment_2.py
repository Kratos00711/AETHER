"""Run E3 amendment 2 with P5 precision-qualified sample counts and fresh seeds."""
from __future__ import annotations
import hashlib, json, os, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src")); sys.path.insert(0,str(ROOT))
from scripts.run_phase9_e3_allocator import run

def main()->None:
    commit=subprocess.run(["git","rev-parse","HEAD"],cwd=ROOT,check=True,capture_output=True,text=True).stdout.strip()
    os.environ["AETHER_GIT_COMMIT"]=commit
    result=run("configs/phase9/amendment_e3_v2",trend_bootstrap_seed=1031008488)
    result["run_id"]="AETHER-P9-E3-ALLOCATOR-AMENDMENT-2-2026-11-29-001"
    result["amendment_id"]="P9-E3-AMENDMENT-2"
    result["commit_hash"]=commit
    result["seed_family_entropy"]=2026112931
    result["sample_size_rationale"]="Matches the historical P5 precision reanalysis: N4=30, N16=30, N64=117, N256=40. N4/N16 already met the approved absolute 0.01 normalized CI half-width target at 30 seeds; N64 used 117 and N256 used 40. See results/phase5/P5_PRECISION_REANALYSIS.md."
    result["retired_e3_seed_families"]={"P8_original":[1337729046,370685113,724625319,3089538399,4203779620,3580329708],
        "amendment_1":[2361985383,1568293261,1286310263,2143578497,3702210281,2421043264]}
    result["seed_manifest_sha256"]=hashlib.sha256((ROOT/"prereg/amendment_E3_v2.json").read_bytes()).hexdigest()
    result["source_sha256"]["scripts/run_phase9_e3_amendment_2.py"]=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    out=ROOT/"results/phase9/E3_ALLOCATOR_CONFIRMATORY_RESULTS_AMENDMENT_2.json"
    out.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"run_id":result["run_id"],"seed_role":result["seed_role"],
        "n_records":len(result["equal_simulation_budget"]["records"]),
        "trend":result["equal_simulation_budget"]["h3_gap_growth"],
        "output":str(out.relative_to(ROOT))},indent=2))
if __name__=="__main__": main()
