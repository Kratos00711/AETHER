#!/usr/bin/env python3
"""Resumable, progress-journaled integrated pytest runner (AETHER v7.28)."""
from __future__ import annotations
import argparse, json, os, signal, subprocess, sys, time
from pathlib import Path


def load_events(path):
    events=[]
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            try: events.append(json.loads(line))
            except json.JSONDecodeError: pass
    return events


def summarize(events):
    by_node={}
    for event in events:
        if event.get("kind")=="test_report":
            by_node.setdefault(event["nodeid"], []).append(event)
    counts={"passed":0,"failed":0,"skipped":0,"incomplete":0}
    for rows in by_node.values():
        outcomes={(r.get("when"),r.get("outcome")) for r in rows}
        if any(outcome=="failed" for _,outcome in outcomes):
            counts["failed"]+=1
        elif ("call","passed") in outcomes:
            counts["passed"]+=1
        elif any(outcome=="skipped" for _,outcome in outcomes):
            counts["skipped"]+=1
        else:
            counts["incomplete"]+=1
    counts["tests_with_reports"]=len(by_node)
    return counts


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--root",default=".")
    ap.add_argument("--max-seconds",type=float,default=240.0)
    ap.add_argument("--resume",action="store_true")
    ap.add_argument("--progress",default="diagnostics/integrated_suite_v728_progress.jsonl")
    ap.add_argument("--log",default="diagnostics/integrated_suite_v728.log")
    ap.add_argument("--status",default="diagnostics/integrated_suite_v728_status.json")
    ns=ap.parse_args(); root=Path(ns.root).resolve()
    progress=root/ns.progress; log=root/ns.log; status=root/ns.status
    progress.parent.mkdir(parents=True,exist_ok=True)
    env=os.environ.copy()
    existing=env.get("PYTHONPATH","")
    env["PYTHONPATH"]=os.pathsep.join([str(root/"src"),str(root/"tools"),existing])
    env["AETHER_V728_PROGRESS"]=str(progress)
    env["AETHER_V728_STATUS"]=str(status)
    env["AETHER_V728_LOG"]=str(log)
    env["AETHER_V728_RESUME"]="1" if ns.resume else "0"
    command=[sys.executable,"-m","pytest","-q","--durations=20","-p","pytest_progress_plugin_v728"]
    start=time.time()
    with log.open("a",encoding="utf-8") as output:
        output.write("\n===== RUN START "+time.strftime("%Y-%m-%d %H:%M:%S")+" =====\n")
        output.flush()
        proc=subprocess.Popen(command,cwd=root,env=env,stdout=output,stderr=subprocess.STDOUT,
                              start_new_session=(os.name=="posix"))
        timed_out=False
        while proc.poll() is None:
            elapsed=time.time()-start
            state={"status":"running","pid":proc.pid,"elapsed_seconds":elapsed,
                   "progress":str(progress),"log":str(log),"resume":ns.resume,
                   "counts":summarize(load_events(progress))}
            status.write_text(json.dumps(state,indent=2)+"\n",encoding="utf-8")
            if ns.max_seconds>0 and elapsed>=ns.max_seconds:
                timed_out=True
                if os.name=="posix":
                    try: os.killpg(proc.pid,signal.SIGTERM)
                    except ProcessLookupError: pass
                else: proc.terminate()
                try: proc.wait(timeout=8)
                except subprocess.TimeoutExpired:
                    if os.name=="posix":
                        try: os.killpg(proc.pid,signal.SIGKILL)
                        except ProcessLookupError: pass
                    else: proc.kill()
                    proc.wait()
                break
            time.sleep(1)
        rc=proc.poll()
        counts=summarize(load_events(progress))
        complete_resume = (
            ns.resume and rc == 5 and counts["failed"] == 0
            and counts["incomplete"] == 0 and counts["passed"] > 0
        )
        result={"status":"timed_out" if timed_out else (
                    "passed" if rc==0 or complete_resume else "failed"),
                "returncode":(0 if complete_resume else rc),"elapsed_seconds":time.time()-start,
                "counts":counts,"progress":str(progress),"log":str(log),
                "resume_supported":True}
        status.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
        output.write("===== RUN END "+json.dumps(result,sort_keys=True)+" =====\n")
    print(json.dumps(result,sort_keys=True))
    return 0 if result["status"] == "passed" else 2

if __name__=="__main__":
    raise SystemExit(main())
