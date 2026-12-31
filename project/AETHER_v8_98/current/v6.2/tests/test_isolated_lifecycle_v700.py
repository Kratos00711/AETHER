import hashlib, sys
import pytest
from aether_v6.baseline_instrumentation_v668 import ExecutionContext
from aether_v6.isolated_lifecycle_v700 import run_isolated_lifecycle

H1=hashlib.sha256(b"v700-seeds").hexdigest()
H2=hashlib.sha256(b"v700-worlds").hexdigest()
CTX=ExecutionContext("v700-toy","equal_wallclock","v700-block",H1,H2,"hw","sw",7)


def test_isolated_lifecycle_measures_each_phase_and_whole_pipeline(tmp_path):
    phases={"setup":[sys.executable,"-c","print('setup')"],
            "training":[sys.executable,"-c","print('train')"],
            "test":[sys.executable,"-c","print('test')"]}
    result, record=run_isolated_lifecycle(phases,context=CTX,output_dir=tmp_path,
        method_id="toy",test_episodes=4)
    assert list(result["phase_results"]) == ["setup","training","test"]
    assert record.setup_seconds is not None and record.training_seconds is not None
    assert record.test_seconds is not None and record.test_episodes == 4
    assert record.end_to_end_wall_seconds >= record.setup_seconds
    assert record.end_to_end_wall_seconds > 0


def test_isolated_lifecycle_rejects_unknown_phase(tmp_path):
    with pytest.raises(ValueError,match="unsupported lifecycle phases"):
        run_isolated_lifecycle({"fit":[sys.executable,"-c","pass"]},
            context=CTX,output_dir=tmp_path,method_id="toy")


def test_isolated_lifecycle_does_not_return_aggregate_on_failed_phase(tmp_path):
    phases={"setup":[sys.executable,"-c","raise SystemExit(3)"]}
    with pytest.raises(RuntimeError,match="phase 'setup' failed"):
        run_isolated_lifecycle(phases,context=CTX,output_dir=tmp_path,method_id="toy")



def test_isolated_lifecycle_failure_after_success_keeps_diagnostic_phase_outputs(tmp_path):
    phases = {
        "setup": [sys.executable, "-c", "print('setup-ok')"],
        "training": [sys.executable, "-c", "raise SystemExit(9)"],
        "test": [sys.executable, "-c", "print('must-not-run')"],
    }
    with pytest.raises(RuntimeError, match="phase 'training' failed"):
        run_isolated_lifecycle(
            phases, context=CTX, output_dir=tmp_path, method_id="toy"
        )
    setup_stdout_files = list((tmp_path / "00_setup").glob("*.stdout"))
    assert len(setup_stdout_files) == 1
    assert "setup-ok" in setup_stdout_files[0].read_text()
    assert not (tmp_path / "02_test").exists()


def test_isolated_lifecycle_timeout_does_not_return_success_record(tmp_path):
    phases = {
        "setup": [sys.executable, "-c", "import time; time.sleep(5)"],
    }
    with pytest.raises(RuntimeError, match="phase 'setup' failed|measurement worker exceeded safety timeout"):
        run_isolated_lifecycle(
            phases, context=CTX, output_dir=tmp_path, method_id="toy",
            timeout_seconds=0.1,
        )
    # The safety-timeout path raises before a ResourceRecord can be assembled.
    assert (tmp_path / "00_setup").exists()
