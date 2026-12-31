"""Explicitly gated CMake/CTest runner for reviewed upstream BBRL (v7.94).

No command runs unless BOTH --execute and --allow-source-code-execution are supplied.
CMake configure may execute project-controlled CMake code; this is why the second
acknowledgement is separate and mandatory. Commands are argv arrays, never shell strings.
"""
from __future__ import annotations
import json, subprocess, time
from pathlib import Path
from .bayes_rl_bbrl_native_admission_v791 import tree_digest

ALLOWED_STAGES=("configure","build","test")
def run_native_pipeline(admission_report: str|Path, *, source_root: str|Path, build_dir: str|Path,
                        execute: bool=False, allow_source_code_execution: bool=False,
                        timeout_seconds: int=600, parallelism: int=2, runner=subprocess.run) -> dict:
    report=json.loads(Path(admission_report).read_text(encoding="utf-8"))
    blockers=list(report.get("blockers",[]))
    if report.get("admitted_for_manual_configure_review") is not True or blockers:
        raise ValueError("native build refused: admission report is not clear")
    src=Path(source_root).resolve(); bld=Path(build_dir).resolve()
    if not src.is_dir() or not (src/"CMakeLists.txt").is_file(): raise ValueError("source root must contain CMakeLists.txt")
    identity=report.get("source_identity",{})
    expected=(identity.get("tree_snapshot") or {}).get("sha256") if isinstance(identity,dict) else None
    actual=tree_digest(src).get("sha256")
    if not expected or expected != actual: raise ValueError("source-tree fingerprint is missing or differs from admitted evidence")
    if timeout_seconds < 1 or timeout_seconds > 7200: raise ValueError("timeout_seconds must be in [1,7200]")
    if parallelism < 1 or parallelism > 64: raise ValueError("parallelism must be in [1,64]")
    cmds={"configure":["cmake","-S",str(src),"-B",str(bld)],
          "build":["cmake","--build",str(bld),"--parallel",str(parallelism)],
          "test":["ctest","--test-dir",str(bld),"--output-on-failure"]}
    base={"schema":"aether.bbrl.native_build_execution.v794","commands":cmds,
          "executed":False,"native_buildability_established":False,"native_algorithm_parity_established":False}
    if not execute: return base | {"status":"plan_only","reason":"pass execute=True to run; no source code was executed"}
    if not allow_source_code_execution: raise PermissionError("explicit allow_source_code_execution acknowledgement is required")
    bld.mkdir(parents=True,exist_ok=True); outcomes=[]
    for stage in ALLOWED_STAGES:
        started=time.monotonic()
        try:
            cp=runner(cmds[stage],cwd=str(src if stage=="configure" else bld),capture_output=True,
                      text=True,timeout=timeout_seconds,check=False,shell=False)
            item={"stage":stage,"returncode":cp.returncode,"stdout":cp.stdout,"stderr":cp.stderr,
                  "duration_seconds":round(time.monotonic()-started,6),"timed_out":False}
        except subprocess.TimeoutExpired as exc:
            item={"stage":stage,"returncode":None,"stdout":exc.stdout or "","stderr":exc.stderr or "",
                  "duration_seconds":round(time.monotonic()-started,6),"timed_out":True}
        outcomes.append(item)
        if item["timed_out"] or item["returncode"] != 0: break
    success=len(outcomes)==3 and all(x["returncode"]==0 and not x["timed_out"] for x in outcomes)
    return base | {"executed":True,"status":"completed" if success else "failed",
                   "stages":outcomes,"native_buildability_established":success,
                   "native_algorithm_parity_established":False,
                   "note":"A successful native build and CTest run do not establish algorithm parity."}
