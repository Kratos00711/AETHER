import importlib.util
from pathlib import Path

MODULE_PATH = Path(__file__).parents[1] / "tools" / "audit_experiment_launchers_v724.py"
spec = importlib.util.spec_from_file_location("launcher_audit_v724", MODULE_PATH)
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)


def test_inventory_detects_seed_and_cli_signals(tmp_path):
    source = tmp_path / "runner.py"
    source.write_text("import argparse\nrng = make_rng(seed=7)\nif __name__ == '__main__': pass\n")
    result = mod.build_inventory(tmp_path, ["runner.py"])
    assert result["python_files_scanned"] == 1
    assert result["candidate_files"] == 1
    assert "seed" in result["candidates"][0]["seed_or_experiment_signals"]


def test_inventory_keeps_scope_and_discovery_limitation(tmp_path):
    (tmp_path / "plain.py").write_text("def add(a, b): return a+b\n")
    result = mod.build_inventory(tmp_path, ["plain.py"])
    assert result["candidate_files"] == 0
    assert "Static discovery only" in result["interpretation"]
