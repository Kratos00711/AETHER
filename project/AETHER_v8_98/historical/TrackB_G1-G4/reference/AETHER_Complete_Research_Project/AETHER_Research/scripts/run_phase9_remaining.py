"""Complete P9 after the documented E3 runtime amendment; never replay used seeds."""
from __future__ import annotations
import hashlib, json, os, subprocess, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
RUNS=[
    ("E3_AMENDMENT_1","scripts/run_phase9_e3_amendment.py","results/phase9/E3_ALLOCATOR_CONFIRMATORY_RESULTS_AMENDMENT_1.json"),
    ("E4","scripts/run_phase9_e4_probe.py","results/phase9/E4_PROBE_CONFIRMATORY_RESULTS.json"),
    ("E5","scripts/run_phase9_e5_predictive_index.py","results/phase9/E5_PREDICTIVE_INDEX_CONFIRMATORY_RESULTS.json"),
    ("E6","scripts/run_phase9_e6_shift.py","results/phase9/E6_SHIFT_CONFIRMATORY_RESULTS.json"),
    ("E7","scripts/run_phase9_e7_ablations.py","results/phase9/E7_ABLATION_CONFIRMATORY_RESULTS.json"),
]
def sha(p:Path)->str: return hashlib.sha256(p.read_bytes()).hexdigest()
def git(*args:str)->str: return subprocess.run(["git",*args],cwd=ROOT,check=True,capture_output=True,text=True).stdout.strip()

def main()->None:
    manifest=json.loads((ROOT/"prereg/seed_manifest_test.json").read_text())
    integrity=json.loads((ROOT/"prereg/freeze_integrity.json").read_text())
    amend=json.loads((ROOT/"prereg/amendment_E3_v1.json").read_text())
    usage_path=ROOT/"results/phase9/P9_TEST_SEED_USAGE.json"
    usage=json.loads(usage_path.read_text())
    if git("rev-parse","prereg-freeze^{commit}") != git("rev-parse","HEAD"):
        if git("rev-parse","p9-amendment-e3-v1^{commit}") != git("rev-parse","HEAD"):
            raise SystemExit("HEAD must be the P9 E3 amendment commit/tag")
    if sha(ROOT/"prereg/seed_manifest_test.json")!=integrity["seed_manifest_sha256"]:
        raise SystemExit("Original P8 seed manifest changed")
    if sha(ROOT/"prereg/prereg_v1.md")!=integrity["prereg_sha256"]:
        raise SystemExit("Original P8 preregistration changed")
    for rel,h in integrity["config_sha256"].items():
        if sha(ROOT/rel)!=h: raise SystemExit(f"Frozen P8 config changed: {rel}")
    for rel,h in integrity["source_sha256"].items():
        if sha(ROOT/rel)!=h: raise SystemExit(f"Frozen P8 source changed: {rel}")
    if sha(ROOT/"prereg/amendment_E3_v1.json") != usage.get("amendment_seed_manifest_sha256"):
        raise SystemExit("E3 amendment seed manifest hash mismatch")
    for rel,h in amend["config_sha256"].items():
        if sha(ROOT/rel)!=h: raise SystemExit(f"E3 amendment config changed: {rel}")
    for rel,h in amend["source_sha256"].items():
        if sha(ROOT/rel)!=h: raise SystemExit(f"E3 amendment source changed: {rel}")
    status={x["experiment"]:x["status"] for x in usage["runs"]}
    if status.get("E1")!="completed" or status.get("E2")!="completed":
        raise SystemExit("E1/E2 completed results must be preserved before continuation")
    for experiment, rel in [("E1","results/phase9/E1_ESTIMATOR_CONFIRMATORY_RESULTS.json"),
                            ("E2","results/phase9/E2_THINK_CONFIRMATORY_RESULTS.json")]:
        entry=next(x for x in usage["runs"] if x["experiment"]==experiment)
        output=ROOT/rel
        if not output.is_file() or sha(output)!=entry.get("output_sha256"):
            raise SystemExit(f"Completed {experiment} output no longer matches its usage ledger")
        result=json.loads(output.read_text())
        if result.get("commit_hash")!=git("rev-parse","prereg-freeze^{commit}"):
            raise SystemExit(f"Completed {experiment} was not run from the P8 freeze commit")
    if status.get("E3")!="abandoned_no_retry":
        raise SystemExit("Original E3 seed family must remain abandoned; never replay it")
    for experiment,_,out in RUNS:
        if status.get(experiment)!="not_started":
            raise SystemExit(f"{experiment} is not in not_started state; refusing seed replay")
        if (ROOT/out).exists(): raise SystemExit(f"Output already exists; refusing replay: {out}")
    commit=git("rev-parse","HEAD")
    os.environ["AETHER_GIT_COMMIT"]=commit
    for experiment,script,out_rel in RUNS:
        entry=next(x for x in usage["runs"] if x["experiment"]==experiment)
        entry.update({"status":"started","started_unix_utc":int(time.time()),"commit_hash":commit})
        usage_path.write_text(json.dumps(usage,indent=2)+"\n")
        try:
            subprocess.run([sys.executable,script],cwd=ROOT,check=True,env=os.environ.copy())
            out=ROOT/out_rel
            if not out.is_file(): raise RuntimeError(f"runner did not create {out_rel}")
            result=json.loads(out.read_text())
            if result.get("seed_role")!="confirmatory_test": raise RuntimeError(f"{experiment} has wrong seed role")
            entry.update({"status":"completed","completed_unix_utc":int(time.time()),
                "output_sha256":sha(out),"result_run_id":result.get("run_id")})
            usage_path.write_text(json.dumps(usage,indent=2)+"\n")
        except Exception as exc:
            entry.update({"status":"failed_no_retry","failed_unix_utc":int(time.time()),
                "error_type":type(exc).__name__,"error":str(exc)})
            usage_path.write_text(json.dumps(usage,indent=2)+"\n")
            raise
    results={}
    paths={"E1":"results/phase9/E1_ESTIMATOR_CONFIRMATORY_RESULTS.json",
        "E2":"results/phase9/E2_THINK_CONFIRMATORY_RESULTS.json",
        "E3":"results/phase9/E3_ALLOCATOR_CONFIRMATORY_RESULTS_AMENDMENT_1.json",
        "E4":"results/phase9/E4_PROBE_CONFIRMATORY_RESULTS.json",
        "E5":"results/phase9/E5_PREDICTIVE_INDEX_CONFIRMATORY_RESULTS.json",
        "E6":"results/phase9/E6_SHIFT_CONFIRMATORY_RESULTS.json",
        "E7":"results/phase9/E7_ABLATION_CONFIRMATORY_RESULTS.json"}
    for exp,rel in paths.items():
        p=ROOT/rel
        if not p.is_file(): raise RuntimeError(f"Missing P9 output {rel}")
        results[exp]={"path":rel,"sha256":sha(p)}
    index={"run_id":"AETHER-P9-RUN-INDEX-AMENDMENT-1-2026-11-29-001",
        "p8_freeze_tag":"prereg-freeze","p8_freeze_commit":git("rev-parse","prereg-freeze^{commit}"),
        "p9_amendment_tag":"p9-amendment-e3-v1","p9_amendment_commit":commit,
        "master_plan_sha256":manifest["master_plan_sha256"],
        "p8_seed_manifest_sha256":integrity["seed_manifest_sha256"],
        "p9_e3_amendment_seed_manifest_sha256":sha(ROOT/"prereg/amendment_E3_v1.json"),
        "usage_ledger":"results/phase9/P9_TEST_SEED_USAGE.json",
        "results":results,"abandoned_attempts":[{"experiment":"E3","status":"abandoned_no_retry",
            "reason":"original E3 attempt hit the 300-second command timeout; original seed streams retired"}],
        "all_experiments_completed":True}
    (ROOT/"results/phase9/P9_RUN_INDEX.json").write_text(json.dumps(index,indent=2)+"\n")
    print(json.dumps(index,indent=2))

if __name__=="__main__": main()
