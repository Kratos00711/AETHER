from pathlib import Path

from tools.audit_experiment_launchers_v728 import build


def test_windows_paths_keep_experiment_classification_and_unguarded_signal(tmp_path):
    source = tmp_path / "experiments" / "synthetic_runner.py"
    source.parent.mkdir()
    source.write_text(
        "import numpy as np\n"
        "def run():\n"
        "    return np.random.default_rng(41)\n"
        "def main():\n"
        "    run_bmps_full_pipeline()\n",
        encoding="utf-8",
    )

    inventory = build(tmp_path, ["experiments"])

    assert inventory["experiment_files_scanned"] == 1
    assert inventory["experiment_seed_generators"][0]["path"] == "experiments/synthetic_runner.py"
    call_sites = inventory["experiment_seed_generators"][0]["rng_api_call_sites"]
    assert call_sites[0]["call"] == "default_rng"
    assert call_sites[0]["line"] == 3
    assert len(inventory["experiment_seed_generators"][0]["file_sha256"]) == 64
    assert inventory["experiment_direct_launches"][0]["direct_launch_calls"] == [
        "run_bmps_full_pipeline"
    ]
    assert inventory["static_unguarded_launch_candidates"][0]["path"] == (
        "experiments/synthetic_runner.py"
    )
    assert inventory["candidate_files"][0]["has_main_guard"] is False


def test_main_guard_is_detected_and_its_call_is_reported(tmp_path):
    source = tmp_path / "experiments" / "guarded_runner.py"
    source.parent.mkdir()
    source.write_text(
        "import numpy as np\n"
        "def main():\n"
        "    rng = np.random.default_rng(41)\n"
        "if __name__ == '__main__':\n"
        "    main()\n",
        encoding="utf-8",
    )

    inventory = build(tmp_path, ["experiments"])
    row = inventory["experiment_seed_generators"][0]

    assert row["has_main_guard"] is True
    assert row["main_guard_calls"] == ["main"]
    assert row["seed_bearing_main_guard_without_manifest_signal"] is True


def test_seed_arguments_to_library_calls_are_reported_as_handoff_signals(tmp_path):
    from tools.audit_experiment_launchers_v728 import inspect

    source = tmp_path / "experiments" / "passes_seed_to_library.py"
    source.parent.mkdir()
    source.write_text(
        "def run(seed):\n    return external_library.evaluate(seed=seed)\n"
        "if __name__ == '__main__':\n    run(seed=42)\n",
        encoding="utf-8",
    )
    row = inspect(source, tmp_path)
    assert len(row["seed_handoff_call_sites"]) == 2
    assert all("seed" in item["keywords"] for item in row["seed_handoff_call_sites"])
    assert row["seed_bearing_main_guard_without_manifest_signal"] is True


def test_python_random_constructor_is_counted_as_rng_api(tmp_path):
    from tools.audit_experiment_launchers_v728 import inspect

    source = tmp_path / "experiments" / "uses_python_random.py"
    source.parent.mkdir()
    source.write_text(
        "import random\nrng = random.Random(17)\nvalue = rng.random()\n",
        encoding="utf-8",
    )
    row = inspect(source, tmp_path)
    assert len(row["rng_api_call_sites"]) == 2
    assert all(call["call"] == "random" for call in row["rng_api_call_sites"])
