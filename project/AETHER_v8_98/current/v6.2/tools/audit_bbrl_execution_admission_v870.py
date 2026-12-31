#!/usr/bin/env python3
"""Run the fail-closed BBRL artifact/panel/execution admission audit."""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from aether_v6.bayes_rl_bbrl_admission_v861 import (
    verify_source_archive_record, verify_supplement_records, validate_panel_split,
    validate_run_records, validate_configuration_freeze, validate_resource_records,
    build_execution_admission,
)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("manifest",type=Path)
    ap.add_argument("--base-dir",type=Path,default=Path("."))
    ap.add_argument("--output",type=Path,required=True)
    a=ap.parse_args()
    m=json.loads(a.manifest.read_text(encoding="utf-8"))
    src=verify_source_archive_record(m.get("source_record",{}),
        source_root=m.get("source_root") and (a.base_dir/m["source_root"]),
        archive_path=m.get("source_archive") and (a.base_dir/m["source_archive"]))
    supp=verify_supplement_records(m.get("supplement_records",[]),base_dir=a.base_dir)
    panel=validate_panel_split(m.get("panel",{}))
    runs=validate_run_records(m.get("run_records",[]),mode=m.get("comparison_mode"))
    config=validate_configuration_freeze(m.get("configuration",{}),m.get("panel",{}))
    resources=validate_resource_records(m.get("resource_records",[]),mode=m.get("comparison_mode"))
    admission=build_execution_admission(source_audit=src,supplement_audit=supp,
        panel_audit=panel,run_audit=runs,config_audit=config,resource_audit=resources,
        native_build=m.get("native_build"))
    result={"schema":"aether.bbrl.admission_cli_result.v870","fixture_only":m.get("fixture_only",False),
        "components":{"source":src,"supplements":supp,"panel":panel,"runs":runs,
                      "configuration":config,"resources":resources},
        "execution_admission":admission}
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print(json.dumps({"admission":admission["admission"],
        "failed_components":admission["failed_components"],"output":str(a.output)}))
    return 0 if admission["admission"]=="READY_FOR_MANUAL_REVIEW" else 2

if __name__=="__main__":
    raise SystemExit(main())
