import json
from pathlib import Path
from aether_v6.bayes_rl_bbrl_toolchain_preflight_v790 import run_preflight, _tree_digest

def test_preflight_writes_nonexecution_contract(tmp_path, monkeypatch):
    fakebin=tmp_path/"bin"; fakebin.mkdir()
    for exe, version in [("cmake", "cmake version 3.29"), ("c++", "c++ (GCC) 14.1")]:
        p=fakebin/exe; p.write_text(f"#!/bin/sh\necho '{version}'\n"); p.chmod(0o755)
    monkeypatch.setenv("PATH", str(fakebin))
    src=tmp_path/"src"; src.mkdir(); (src/"main.cpp").write_text("int main(){}\n")
    out=tmp_path/"out"
    r=run_preflight(out, src)
    assert r["minimum_preflight"]["ready_for_cmake_configure_attempt"] is True
    assert r["execution_scope"]["source_build_executed"] is False
    assert r["source_snapshot"]["file_count"] == 1
    j=json.loads((out/"AETHER_BBRL_TOOLCHAIN_PREFLIGHT_v790.json").read_text())
    assert len(j["source_snapshot"]["sha256"]) == 64
    assert (out/"AETHER_BBRL_TOOLCHAIN_PREFLIGHT_v790.md").is_file()

def test_missing_required_tool_fails_closed(tmp_path, monkeypatch):
    monkeypatch.setenv("PATH", str(tmp_path/"empty")); (tmp_path/"empty").mkdir()
    r=run_preflight(tmp_path/"out")
    assert r["minimum_preflight"]["ready_for_cmake_configure_attempt"] is False
    assert set(r["minimum_preflight"]["missing_or_failed"]) == {"cmake", "cxx"}

def test_pkg_config_package_validation(tmp_path):
    import pytest
    with pytest.raises(ValueError): run_preflight(tmp_path/"out", pkg_config_packages=["-evil"])
