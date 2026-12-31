"""Progress journal plugin for the AETHER v7.28 integrated test suite."""
from __future__ import annotations
import json
import os
from pathlib import Path
import time

def _path(config):
    return Path(os.environ.get("AETHER_V728_PROGRESS", "diagnostics/integrated_suite_v728_progress.jsonl"))

def _read_events(path):
    events=[]
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            try: events.append(json.loads(line))
            except json.JSONDecodeError: continue
    return events

def _passed_nodeids(events):
    by_node={}
    for event in events:
        if event.get("kind")=="test_report":
            by_node.setdefault(event["nodeid"], []).append(event)
    passed=set()
    for nodeid, rows in by_node.items():
        outcomes={(r.get("when"),r.get("outcome")) for r in rows}
        call_pass=("call","passed") in outcomes
        has_failure=any(outcome=="failed" for _,outcome in outcomes)
        if call_pass and not has_failure:
            passed.add(nodeid)
    return passed

def pytest_sessionstart(session):
    path=_path(session.config); path.parent.mkdir(parents=True,exist_ok=True)
    event={"kind":"session_start","timestamp":time.time(),"resume":os.environ.get("AETHER_V728_RESUME")=="1"}
    with path.open("a",encoding="utf-8") as f: f.write(json.dumps(event)+"\n")

def pytest_collection_modifyitems(session, config, items):
    if os.environ.get("AETHER_V728_RESUME")!="1": return
    path=_path(config)
    passed=_passed_nodeids(_read_events(path))
    if not passed: return
    kept=[item for item in items if item.nodeid not in passed]
    deselected=[item for item in items if item.nodeid in passed]
    if deselected:
        items[:]=kept
        config.hook.pytest_deselected(items=deselected)

def pytest_runtest_logreport(report):
    path=_path(report.config) if hasattr(report,"config") else Path(os.environ.get("AETHER_V728_PROGRESS","diagnostics/integrated_suite_v728_progress.jsonl"))
    event={
        "kind":"test_report","timestamp":time.time(),"nodeid":report.nodeid,
        "when":report.when,"outcome":report.outcome,"duration":float(report.duration),
        "longrepr":str(report.longrepr)[:4000] if report.failed else None,
    }
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("a",encoding="utf-8") as f: f.write(json.dumps(event,ensure_ascii=False)+"\n")

def pytest_sessionfinish(session, exitstatus):
    path=_path(session.config)
    event={"kind":"session_finish","timestamp":time.time(),"exitstatus":int(exitstatus)}
    with path.open("a",encoding="utf-8") as f: f.write(json.dumps(event)+"\n")
    events=_read_events(path)
    by_node={}
    for row in events:
        if row.get("kind")=="test_report":
            by_node.setdefault(row["nodeid"], []).append(row)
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
    status_path=Path(os.environ.get(
        "AETHER_V728_STATUS","diagnostics/integrated_suite_v728_status.json"
    ))
    status_path.parent.mkdir(parents=True,exist_ok=True)
    result={
        "status":"passed" if int(exitstatus)==0 and counts["failed"]==0 and counts["incomplete"]==0 else "failed",
        "returncode":int(exitstatus),
        "counts":{**counts,"tests_with_reports":len(by_node)},
        "progress":str(path),
        "log":os.environ.get("AETHER_V728_LOG"),
        "completed_by_pytest_plugin":True,
    }
    status_path.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
