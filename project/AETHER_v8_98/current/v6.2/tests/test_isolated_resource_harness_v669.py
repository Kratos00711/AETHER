import hashlib
import os
import sys
from pathlib import Path
import pytest
from aether_v6.baseline_instrumentation_v668 import ExecutionContext
from aether_v6.isolated_resource_harness_v669 import run_isolated_command, measure_isolated_command

H1=hashlib.sha256(b"seed-block-v669").hexdigest()
H2=hashlib.sha256(b"worlds-v669").hexdigest()
CTX=ExecutionContext("smoke","equal_wallclock","seed-block-v669",H1,H2,"test-cpu","test-python",23)


def test_isolated_command_captures_stdout_and_process_resources(tmp_path):
    code="import sys; x=bytearray(8*1024*1024); print('isolated-ok')"
    result=run_isolated_command([sys.executable,"-c",code],output_dir=tmp_path)
    assert result.succeeded
    assert Path(result.stdout_path).read_text().strip()=="isolated-ok"
    assert result.wall_seconds>0
    if os.name == "posix":
        assert result.cpu_seconds is not None and result.cpu_seconds>=0
        assert result.peak_rss_bytes is not None and result.peak_rss_bytes>0


def test_measure_isolated_command_builds_resource_record(tmp_path):
    result,record=measure_isolated_command([sys.executable,"-c","print('ok')"],
        context=CTX,output_dir=tmp_path,method_id="toy",phase="inference",test_episodes=2)
    assert result.succeeded
    assert record.test_episodes==2
    assert record.end_to_end_wall_seconds>0
    assert record.peak_gpu_memory_bytes is None


def test_isolated_command_timeout_is_explicit(tmp_path):
    result=run_isolated_command([sys.executable,"-c","import time; time.sleep(2)"],
                                output_dir=tmp_path,timeout_seconds=.1)
    assert result.timed_out and not result.succeeded


def test_rejects_shell_string_and_invalid_timeout(tmp_path):
    with pytest.raises(ValueError):
        run_isolated_command("echo unsafe",output_dir=tmp_path)
    with pytest.raises(ValueError):
        run_isolated_command([sys.executable,"-c","pass"],output_dir=tmp_path,timeout_seconds=0)


def test_isolated_measurement_labels_requested_phase_not_always_inference(tmp_path):
    result,record=measure_isolated_command([sys.executable,"-c","print('train')"],
        context=CTX,output_dir=tmp_path,method_id="toy",phase="training")
    assert result.succeeded
    assert record.training_seconds == result.wall_seconds
    assert record.inference_seconds is None
    assert record.end_to_end_wall_seconds == result.wall_seconds
    assert "phase=training" in record.notes
    assert record.cpu_seconds is None or "CPU uses sampled process-tree" in record.notes or "direct-child CPU" in record.notes


def test_isolated_measurement_rejects_unknown_phase(tmp_path):
    with pytest.raises(ValueError,match="unsupported phase"):
        measure_isolated_command([sys.executable,"-c","pass"],context=CTX,
            output_dir=tmp_path,method_id="toy",phase="validation_and_test")


def test_timeout_terminates_spawned_descendant_process_group(tmp_path):
    if os.name != "posix":
        pytest.skip("process-group descendant cleanup assertion is POSIX-specific")
    marker=tmp_path/"descendant_survived.txt"
    child_code=("import time,pathlib; time.sleep(1.0); "
                f"pathlib.Path({str(marker)!r}).write_text('survived')")
    parent_code=("import subprocess,sys,time; "
                 f"subprocess.Popen([sys.executable,'-c',{child_code!r}]); "
                 "time.sleep(5)")
    result=run_isolated_command([sys.executable,"-c",parent_code],
        output_dir=tmp_path,timeout_seconds=.15,sample_interval_seconds=.01)
    assert result.timed_out and not result.succeeded
    import time as _time
    _time.sleep(1.2)
    assert not marker.exists(), "a spawned descendant outlived process-group timeout cleanup"


def test_measurement_provenance_distinguishes_not_requested_gpu(tmp_path):
    result=run_isolated_command([sys.executable,"-c","print('ok')"],output_dir=tmp_path)
    assert result.gpu_measurement_method == "not_requested"
    assert result.cpu_measurement_method in {"psutil_sampled_process_tree_cpu", "rusage_direct_child_cpu", "unavailable"}
    assert result.rss_measurement_method in {
        "psutil_sampled_process_tree_sum", "resource_ru_maxrss_direct_child", "unavailable"
    }


@pytest.mark.parametrize("field,value", [
    ("timeout_seconds", float("nan")),
    ("timeout_seconds", float("inf")),
    ("sample_interval_seconds", float("nan")),
    ("sample_interval_seconds", float("inf")),
])
def test_isolated_harness_rejects_nonfinite_timing_controls(tmp_path, field, value):
    kwargs = {field: value}
    with pytest.raises(ValueError):
        run_isolated_command([sys.executable, "-c", "pass"], output_dir=tmp_path, **kwargs)
