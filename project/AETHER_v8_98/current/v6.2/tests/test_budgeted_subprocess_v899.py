import os, sys, time
import pytest
from aether_v6.budgeted_subprocess_v899 import run_whole_phase, read_cgroup_v2_memory_peak_bytes

def test_successful_phase_is_valid():
    r=run_whole_phase([sys.executable,"-c","print('ok')"],budget_seconds=2)
    assert r["completed"] and r["result_valid"] and not r["timed_out"]
    assert r["budget_scope"] == "whole_subprocess_phase"

def test_timeout_rejects_partial_output():
    r=run_whole_phase([sys.executable,"-c","import time; print('partial',flush=True); time.sleep(3)"],budget_seconds=1.5)
    assert r["timed_out"] and not r["result_valid"] and r["partial_output_rejected"]
    assert "partial" in r["stdout"]

def test_process_group_descendant_is_cleaned_up():
    if os.name != "posix": pytest.skip("POSIX process groups only")
    code="import subprocess,sys,time; subprocess.Popen([sys.executable,'-c','import time; time.sleep(30)']); time.sleep(30)"
    r=run_whole_phase([sys.executable,"-c",code],budget_seconds=.15)
    assert r["timed_out"] and not r["result_valid"]

def test_invalid_budget_rejected():
    with pytest.raises(ValueError): run_whole_phase([sys.executable,"-c","pass"],budget_seconds=0)

def test_cgroup_peak_reader(tmp_path):
    (tmp_path/"memory.peak").write_text("12345")
    assert read_cgroup_v2_memory_peak_bytes(tmp_path)==12345
    (tmp_path/"memory.peak").write_text("bad")
    assert read_cgroup_v2_memory_peak_bytes(tmp_path) is None
