import json, sys
import pytest
from aether_v6.bbrl_budget_pipeline_v900 import run_bbrl_pipeline
PY=sys.executable
def phase(name,code,**kw): return {"name":name,"argv":[PY,"-c",code],**kw}
def test_successful_two_phase_pipeline(tmp_path):
 r=run_bbrl_pipeline([phase("one","print('ok')"),phase("two","print('done')")],output_dir=tmp_path); assert r["pipeline_valid"] and r["phase_count_executed"]==2
def test_timeout_stops_later_phases(tmp_path):
 r=run_bbrl_pipeline([phase("slow","import time; time.sleep(2)",budget_seconds=.05),phase("later","print('no')")],output_dir=tmp_path); assert not r["pipeline_valid"] and r["phase_count_executed"]==1 and r["phases"][0]["timed_out"]
def test_nonzero_exit_stops_pipeline(tmp_path):
 r=run_bbrl_pipeline([phase("bad","raise SystemExit(7)"),phase("later","print('no')")],output_dir=tmp_path); assert not r["pipeline_valid"] and r["phases"][0]["returncode"]==7
def test_expected_output_hash_recorded(tmp_path):
 target=tmp_path/"artifact.dat"; r=run_bbrl_pipeline([phase("make",f"from pathlib import Path; Path({str(target)!r}).write_text('abc')",expected_outputs=[str(target)])],output_dir=tmp_path); assert r["pipeline_valid"] and r["phases"][0]["expected_outputs"][0]["sha256"]
def test_missing_expected_output_invalidates(tmp_path):
 r=run_bbrl_pipeline([phase("missing","print('ok')",expected_outputs=["absent.bin"])],output_dir=tmp_path); assert not r["pipeline_valid"] and not r["phases"][0]["outputs_valid"]
def test_phase_log_is_persisted(tmp_path):
 run_bbrl_pipeline([phase("alpha","print('x')")],output_dir=tmp_path); assert (tmp_path/"00_alpha.json").is_file() and json.loads((tmp_path/"PIPELINE_SUMMARY.json").read_text())["phase_count_executed"]==1
def test_duplicate_phase_names_rejected(tmp_path):
 with pytest.raises(ValueError): run_bbrl_pipeline([phase("same","pass"),phase("same","pass")],output_dir=tmp_path)
def test_empty_argv_rejected(tmp_path):
 with pytest.raises(ValueError): run_bbrl_pipeline([{"name":"bad","argv":[]}],output_dir=tmp_path)
def test_invalid_expected_output_schema_rejected(tmp_path):
 with pytest.raises(ValueError): run_bbrl_pipeline([{"name":"bad","argv":[PY,"-c","pass"],"expected_outputs":[None]}],output_dir=tmp_path)
def test_invalid_default_budget_rejected(tmp_path):
 with pytest.raises(ValueError): run_bbrl_pipeline([phase("x","pass")],output_dir=tmp_path,default_budget_seconds=0)
def test_per_phase_budget_override(tmp_path):
 r=run_bbrl_pipeline([phase("fast","print('ok')",budget_seconds=2)],output_dir=tmp_path,default_budget_seconds=1); assert r["pipeline_valid"] and r["phases"][0]["budget_seconds"]==2
def test_empty_pipeline_rejected_from_admission(tmp_path):
 r=run_bbrl_pipeline([],output_dir=tmp_path); assert not r["pipeline_valid"] and r["analysis_admission"]=="rejected"
