import importlib.util
from pathlib import Path

MODULE_PATH = Path(__file__).parents[1] / "tools" / "run_tests_bounded_v723.py"
spec = importlib.util.spec_from_file_location("bounded_v723", MODULE_PATH)
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)


def test_summary_counts_statuses_and_sorts_slowest():
    rows = [
        {"file": "a", "status": "passed", "elapsed_seconds": 1.0},
        {"file": "b", "status": "timeout", "elapsed_seconds": 3.0},
        {"file": "c", "status": "failed", "elapsed_seconds": 2.0},
    ]
    summary = mod._summary(rows)
    assert summary["counts"] == {"passed": 1, "failed": 1, "timeout": 1}
    assert summary["slowest_files"][0]["file"] == "b"


def test_atomic_checkpoint_is_valid_json_and_replaces_file(tmp_path):
    path = tmp_path / "nested" / "checkpoint.json"
    mod._atomic_json(path, {"results": [{"status": "passed"}]})
    mod._atomic_json(path, {"results": [{"status": "timeout"}]})
    import json
    assert json.loads(path.read_text())["results"][0]["status"] == "timeout"
    assert not list(path.parent.glob("*.tmp"))
