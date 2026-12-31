"""Fail-closed orchestration adapter for native BBRL phases (v9.00)."""
from __future__ import annotations
import hashlib, json, time
from pathlib import Path
from typing import Iterable, Mapping
from aether_v6.budgeted_subprocess_v899 import run_whole_phase
SCHEMA = "aether.bbrl_budget_pipeline.v900"

def sha256_file(path: str | Path) -> str | None:
    p=Path(path)
    if not p.is_file(): return None
    h=hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024), b""): h.update(chunk)
    return h.hexdigest()

def run_bbrl_pipeline(phases: Iterable[Mapping], *, output_dir: str | Path, default_budget_seconds: float=90.0, cwd: str | Path | None=None) -> dict:
    """Run named argv phases sequentially; stop at first invalid phase."""
    phases=list(phases)
    if not (0.01 <= float(default_budget_seconds) <= 86400): raise ValueError("default_budget_seconds must be in [0.01,86400]")
    out=Path(output_dir); out.mkdir(parents=True,exist_ok=True)
    records=[]; started=time.monotonic(); seen=set(); pipeline_valid=True
    for index,phase in enumerate(phases):
        name=phase.get("name"); argv=phase.get("argv"); budget=phase.get("budget_seconds",default_budget_seconds); expected=phase.get("expected_outputs",[])
        if not isinstance(name,str) or not name or name in seen: raise ValueError("phase names must be non-empty and unique")
        seen.add(name)
        if not isinstance(argv,(list,tuple)) or not argv: raise ValueError(f"{name}: argv must be a non-empty list")
        if not isinstance(expected,(list,tuple)) or any(not isinstance(x,str) or not x for x in expected): raise ValueError(f"{name}: expected_outputs must be a list of paths")
        rec=run_whole_phase(argv,cwd=cwd,budget_seconds=float(budget)); rec.update(phase_name=name,phase_index=index,expected_outputs=[])
        for item in expected:
            p=Path(item)
            if not p.is_absolute() and cwd is not None: p=Path(cwd)/p
            exists=p.is_file()
            rec["expected_outputs"].append({"path":str(p),"exists":exists,"size_bytes":p.stat().st_size if exists else None,"sha256":sha256_file(p)})
        rec["outputs_valid"]=all(x["exists"] for x in rec["expected_outputs"])
        rec["phase_valid"]=bool(rec["result_valid"] and rec["outputs_valid"])
        safe="".join(c if c.isalnum() or c in "-_." else "_" for c in name)
        (out/f"{index:02d}_{safe}.json").write_text(json.dumps(rec,indent=2)+"\n")
        records.append(rec)
        if not rec["phase_valid"]: pipeline_valid=False; break
    valid=pipeline_valid and bool(records)
    result={"schema":SCHEMA,"budget_scope":"per_phase_whole_subprocess","phase_count_requested":len(phases),"phase_count_executed":len(records),"pipeline_valid":valid,"elapsed_wall_seconds":round(time.monotonic()-started,6),"phases":records,"analysis_admission":"eligible_for_downstream_validation_only" if valid else "rejected"}
    (out/"PIPELINE_SUMMARY.json").write_text(json.dumps(result,indent=2)+"\n")
    return result
