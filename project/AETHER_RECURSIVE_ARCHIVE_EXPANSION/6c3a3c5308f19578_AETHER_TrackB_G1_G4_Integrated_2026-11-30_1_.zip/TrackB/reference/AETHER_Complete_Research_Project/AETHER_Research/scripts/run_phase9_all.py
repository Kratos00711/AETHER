"""Run frozen P9 E1-E7 once, with immutable test-seed usage ledger."""
from __future__ import annotations
import hashlib, json, os, subprocess, sys, time
from pathlib import Path
import yaml
ROOT=Path(__file__).resolve().parents[1]

RUNS=[
    ("E1","scripts/run_phase9_e1_estimators.py","results/phase9/E1_ESTIMATOR_CONFIRMATORY_RESULTS.json"),
    ("E2","scripts/run_phase9_e2_think.py","results/phase9/E2_THINK_CONFIRMATORY_RESULTS.json"),
    ("E3","scripts/run_phase9_e3_allocator.py","results/phase9/E3_ALLOCATOR_CONFIRMATORY_RESULTS.json"),
    ("E4","scripts/run_phase9_e4_probe.py","results/phase9/E4_PROBE_CONFIRMATORY_RESULTS.json"),
    ("E5","scripts/run_phase9_e5_predictive_index.py","results/phase9/E5_PREDICTIVE_INDEX_CONFIRMATORY_RESULTS.json"),
    ("E6","scripts/run_phase9_e6_shift.py","results/phase9/E6_SHIFT_CONFIRMATORY_RESULTS.json"),
    ("E7","scripts/run_phase9_e7_ablations.py","results/phase9/E7_ABLATION_CONFIRMATORY_RESULTS.json"),
]

def sha(path:Path)->str: return hashlib.sha256(path.read_bytes()).hexdigest()
def git(*args:str)->str:
    return subprocess.run(["git",*args],cwd=ROOT,check=True,capture_output=True,text=True).stdout.strip()

def main()->None:
    manifest_path=ROOT/"prereg/seed_manifest_test.json"
    prereg_path=ROOT/"prereg/prereg_v1.md"
    tag="prereg-freeze"
    if not manifest_path.is_file() or not prereg_path.is_file(): raise SystemExit("P8 freeze artifacts are missing")
    manifest=json.loads(manifest_path.read_text(encoding="utf-8"))
    integrity=json.loads((ROOT/"prereg/freeze_integrity.json").read_text(encoding="utf-8"))
    if sha(manifest_path)!=integrity["seed_manifest_sha256"] or sha(prereg_path)!=integrity["prereg_sha256"]:
        raise SystemExit("P8 preregistration or seed manifest changed after freeze")
    if manifest["test_seeds_touched_before_freeze"] is not False:
        raise SystemExit("P8 seed manifest does not attest clean pre-freeze seed boundary")
    if sha(ROOT/"source/TRIAGE_Master_Plan_v1.md")!=manifest["master_plan_sha256"] or integrity["master_plan_sha256"]!=manifest["master_plan_sha256"]:
        raise SystemExit("Frozen master plan hash mismatch")
    if git("rev-parse",f"{tag}^{{commit}}")!=git("rev-parse","HEAD"):
        raise SystemExit("HEAD is not exactly the prereg-freeze tagged commit")
    if git("status","--porcelain"):
        raise SystemExit("Working tree is not clean at confirmatory start")
    for rel,digest in manifest["config_sha256"].items():
        if sha(ROOT/rel)!=digest: raise SystemExit(f"Frozen config changed: {rel}")
    for rel,digest in manifest["source_sha256"].items():
        if sha(ROOT/rel)!=digest: raise SystemExit(f"Frozen source changed: {rel}")
    usage_path=ROOT/"results/phase9/P9_TEST_SEED_USAGE.json"
    if usage_path.exists(): raise SystemExit("P9 usage ledger already exists; test seeds cannot be replayed")
    for _,_,out in RUNS:
        if (ROOT/out).exists(): raise SystemExit(f"P9 result already exists; refusing seed reuse: {out}")
    commit=git("rev-parse","HEAD")
    os.environ["AETHER_GIT_COMMIT"]=commit
    usage={"run_id":"AETHER-P9-TEST-SEED-USAGE-2026-11-29-001",
        "seed_manifest_sha256":sha(manifest_path),"prereg_sha256":sha(prereg_path),
        "master_plan_sha256":manifest["master_plan_sha256"],"frozen_commit":commit,
        "tag":tag,"test_seeds_accessed":True,"runs":[],
        "policy":"Each E1-E7 runner is invoked at most once. A started/failed run is never replayed with the same seed stream."}
    usage_path.parent.mkdir(parents=True,exist_ok=True)
    for experiment,script,out_rel in RUNS:
        entry={"experiment":experiment,"script":script,"output":out_rel,
               "status":"started","started_unix_utc":int(time.time())}
        usage["runs"].append(entry)
        usage_path.write_text(json.dumps(usage,indent=2)+"\n",encoding="utf-8")
        try:
            subprocess.run([sys.executable,script],cwd=ROOT,check=True,env=os.environ.copy())
            output=ROOT/out_rel
            if not output.is_file(): raise RuntimeError(f"runner did not create {out_rel}")
            result=json.loads(output.read_text(encoding="utf-8"))
            if result.get("seed_role")!="confirmatory_test":
                raise RuntimeError(f"{experiment} result has wrong seed role")
            if result.get("commit_hash") not in (None,commit):
                raise RuntimeError(f"{experiment} result commit hash mismatch")
            entry.update({"status":"completed","completed_unix_utc":int(time.time()),
                          "output_sha256":sha(output),"result_run_id":result.get("run_id")})
            usage_path.write_text(json.dumps(usage,indent=2)+"\n",encoding="utf-8")
        except Exception as exc:
            entry.update({"status":"failed_no_retry","failed_unix_utc":int(time.time()),
                          "error_type":type(exc).__name__,"error":str(exc)})
            usage_path.write_text(json.dumps(usage,indent=2)+"\n",encoding="utf-8")
            raise
    index={"run_id":"AETHER-P9-RUN-INDEX-2026-11-29-001","frozen_commit":commit,
        "master_plan_sha256":manifest["master_plan_sha256"],
        "seed_manifest_sha256":sha(manifest_path),"prereg_sha256":sha(prereg_path),
        "results":{experiment:{"path":out,"sha256":sha(ROOT/out)} for experiment,_,out in RUNS},
        "usage_ledger":"results/phase9/P9_TEST_SEED_USAGE.json",
        "usage_ledger_sha256":sha(usage_path),"all_experiments_completed":True}
    (ROOT/"results/phase9/P9_RUN_INDEX.json").write_text(json.dumps(index,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(index,indent=2))

if __name__=="__main__": main()
