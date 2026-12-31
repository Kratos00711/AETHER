"""Isolated subprocess resource measurement for AETHER development workloads.

A fresh worker executes one direct command in an isolated process group on POSIX.
The parent optionally samples the worker process tree for aggregate RSS and NVML
GPU allocations. RUSAGE_CHILDREN CPU/RSS fallback values describe the direct child,
not a complete process tree. Sampling is not an OS-exact high-water mark or
container-wide monitor. Commands use argv/shell=False.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Mapping, Sequence
import json
import math
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

from .baseline_instrumentation_v668 import ExecutionContext
from .bmps_resource_accounting_v664 import ResourceRecord
from .resource_sampling_v670 import ProcessTreeSampler


@dataclass(frozen=True)
class IsolatedProcessResult:
    command: tuple[str, ...]
    returncode: int | None
    timed_out: bool
    wall_seconds: float
    cpu_seconds: float | None
    peak_rss_bytes: int | None
    stdout_path: str
    stderr_path: str
    measurement_platform: str
    sampled_peak_rss_bytes: int | None = None
    peak_gpu_memory_bytes: int | None = None
    rss_measurement_method: str = "unavailable"
    gpu_measurement_method: str = "unavailable"
    cpu_measurement_method: str = "unavailable"
    sampler_samples: int = 0

    @property
    def succeeded(self) -> bool:
        return self.returncode == 0 and not self.timed_out

    def as_dict(self) -> dict:
        return {
            "command": list(self.command), "returncode": self.returncode,
            "timed_out": self.timed_out, "succeeded": self.succeeded,
            "wall_seconds": self.wall_seconds, "cpu_seconds": self.cpu_seconds,
            "peak_rss_bytes": self.peak_rss_bytes,
            "stdout_path": self.stdout_path, "stderr_path": self.stderr_path,
            "measurement_platform": self.measurement_platform,
            "peak_gpu_memory_bytes": self.peak_gpu_memory_bytes,
            "sampled_peak_rss_bytes": self.sampled_peak_rss_bytes,
            "rss_measurement_method": self.rss_measurement_method,
            "gpu_measurement_method": self.gpu_measurement_method,
            "cpu_measurement_method": self.cpu_measurement_method,
            "sampler_samples": self.sampler_samples,
        }


_WORKER = r'''import json, os, signal, subprocess, sys, time
payload=json.loads(sys.argv[1])
try:
    import resource
except ImportError:
    resource=None
start=time.perf_counter()
rc=None; timed_out=False
with open(payload["stdout"], "wb") as out, open(payload["stderr"], "wb") as err:
    # A dedicated session lets timeout cleanup terminate the command and its
    # ordinary descendants without killing the measurement worker.
    child=subprocess.Popen(payload["command"], cwd=payload["cwd"], env=payload["env"],
                           stdout=out, stderr=err, shell=False, start_new_session=(os.name == "posix"))
    with open(payload["pid_file"], "w", encoding="ascii") as pid_file:
        pid_file.write(str(child.pid))
    try:
        rc=child.wait(timeout=payload["timeout"])
    except subprocess.TimeoutExpired:
        timed_out=True
        if os.name == "posix":
            try: os.killpg(child.pid, signal.SIGTERM)
            except ProcessLookupError: pass
            try: child.wait(timeout=1.0)
            except subprocess.TimeoutExpired:
                try: os.killpg(child.pid, signal.SIGKILL)
                except ProcessLookupError: pass
                child.wait()
        else:
            child.kill(); child.wait()
wall=time.perf_counter()-start
cpu=None; peak=None; cpu_method="unavailable"
if resource is not None:
    usage=resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu=float(usage.ru_utime+usage.ru_stime)
    cpu_method="rusage_direct_child_cpu"
    raw=float(usage.ru_maxrss)
    # Linux/BSD report KiB; macOS reports bytes. This is direct-child RSS.
    peak=int(raw if sys.platform == "darwin" else raw*1024)
print(json.dumps({"returncode":rc,"timed_out":timed_out,"wall_seconds":wall,
                  "cpu_seconds":cpu,"cpu_measurement_method":cpu_method,
                  "peak_rss_bytes":peak,"platform":sys.platform}))
'''


def run_isolated_command(command: Sequence[str], *, output_dir: str | os.PathLike,
                         timeout_seconds: float | None = None,
                         cwd: str | os.PathLike | None = None,
                         env: Mapping[str, str] | None = None,
                         gpu_device_index: int | None = None,
                         sample_interval_seconds: float = 0.05) -> IsolatedProcessResult:
    """Run argv in a fresh worker and capture child peak RSS/CPU where supported.

    stdout/stderr are retained as files in output_dir. psutil and pynvml are
    optional; unavailable measurements remain None. Detached descendants are
    outside the process-tree sampling guarantee.
    """
    if isinstance(command, (str, bytes)) or not isinstance(command, Sequence) or not command:
        raise ValueError("command must be a non-empty sequence of argv strings")
    argv=tuple(command)
    if any(not isinstance(x,str) or not x for x in argv):
        raise ValueError("every command argument must be a non-empty string")
    if timeout_seconds is not None and (isinstance(timeout_seconds,bool) or not isinstance(timeout_seconds,(int,float)) or not math.isfinite(timeout_seconds) or timeout_seconds<=0):
        raise ValueError("timeout_seconds must be positive or None")
    if isinstance(sample_interval_seconds,bool) or not isinstance(sample_interval_seconds,(int,float)) or not math.isfinite(sample_interval_seconds) or sample_interval_seconds<=0:
        raise ValueError("sample_interval_seconds must be positive")
    if gpu_device_index is not None and (isinstance(gpu_device_index,bool) or not isinstance(gpu_device_index,int) or gpu_device_index<0):
        raise ValueError("gpu_device_index must be a non-negative integer or None")
    outdir=Path(output_dir); outdir.mkdir(parents=True,exist_ok=True)
    token=f"isolated_{time.time_ns()}_{os.getpid()}"
    stdout_path=outdir/f"{token}.stdout"; stderr_path=outdir/f"{token}.stderr"
    pid_path=outdir/f"{token}.command_pid"
    child_env=os.environ.copy()
    if env is not None:
        for k,v in env.items():
            if not isinstance(k,str) or not isinstance(v,str):
                raise ValueError("env keys and values must be strings")
            child_env[k]=v
    payload={"command":list(argv),"stdout":str(stdout_path),"stderr":str(stderr_path),
             "cwd":str(Path(cwd).resolve()) if cwd is not None else None,
             "env":child_env,"timeout":timeout_seconds,"pid_file":str(pid_path)}
    start=time.perf_counter()
    sampler=ProcessTreeSampler(gpu_device_index=gpu_device_index)
    proc=subprocess.Popen([sys.executable,"-c",_WORKER,json.dumps(payload)],
                          stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,shell=False)
    parent_deadline=(start+timeout_seconds+5) if timeout_seconds else None
    try:
        while proc.poll() is None:
            sampler.sample(proc.pid)
            if parent_deadline is not None and time.perf_counter()>parent_deadline:
                # The worker writes the isolated command PID before waiting.
                # On POSIX it is also the command process-group ID.
                try:
                    command_pid=int(pid_path.read_text().strip())
                    if os.name == "posix": os.killpg(command_pid, signal.SIGKILL)
                except (OSError, ValueError):
                    pass
                proc.kill()
                stdout,stderr=proc.communicate()
                raise RuntimeError("measurement worker exceeded safety timeout; command group cleanup was attempted")
            time.sleep(float(sample_interval_seconds))
        sampler.sample(proc.pid)
        stdout,stderr=proc.communicate()
        if proc.returncode != 0:
            raise RuntimeError(f"isolated measurement worker failed ({proc.returncode}): {stderr[-2000:]}")
        metrics=json.loads(stdout.strip().splitlines()[-1])
    finally:
        sampler.close()
    # Parent wall time includes worker startup and is the conservative end-to-end measure.
    parent_wall=time.perf_counter()-start
    sampled_rss=sampler.peak_rss_bytes
    sampled_cpu=sampler.peak_cpu_seconds
    direct_cpu=metrics["cpu_seconds"]
    cpu_seconds=sampled_cpu if sampled_cpu is not None else direct_cpu
    cpu_method=(sampler.cpu_method if sampled_cpu is not None else metrics["cpu_measurement_method"])
    child_peak=metrics["peak_rss_bytes"]
    # Prefer sampled aggregate process-tree RSS; fall back to the direct-child high-water mark.
    peak_rss=sampled_rss if sampled_rss is not None else child_peak
    rss_method=(sampler.rss_method if sampled_rss is not None else
                ("resource_ru_maxrss_direct_child" if child_peak is not None else "unavailable"))
    return IsolatedProcessResult(
        command=argv, returncode=metrics["returncode"], timed_out=bool(metrics["timed_out"]),
        wall_seconds=float(parent_wall), cpu_seconds=cpu_seconds,
        peak_rss_bytes=peak_rss, stdout_path=str(stdout_path),
        stderr_path=str(stderr_path), measurement_platform=metrics["platform"],
        sampled_peak_rss_bytes=sampled_rss, peak_gpu_memory_bytes=sampler.peak_gpu_memory_bytes,
        rss_measurement_method=rss_method, gpu_measurement_method=sampler.gpu_method,
        cpu_measurement_method=cpu_method, sampler_samples=sampler.samples)


def measure_isolated_command(command: Sequence[str], *, context: ExecutionContext,
                             output_dir: str | os.PathLike, method_id: str,
                             phase: str,
                             timeout_seconds: float | None = None,
                             cwd: str | os.PathLike | None = None,
                             env: Mapping[str,str] | None = None,
                             test_episodes: int | None = None,
                             gpu_device_index: int | None = None) -> tuple[IsolatedProcessResult, ResourceRecord]:
    """Run one isolated phase and return its resource vector.

    `phase` is one of setup/training/tuning/inference/environment/scoring/
    validation/test/logging. Only that component duration is populated. The
    command's measured wall time includes worker startup and is conservative;
    a complete pipeline's wall time must be measured independently when phase
    records are aggregated.
    """
    phase_fields = {
        "setup": "setup_seconds", "training": "training_seconds",
        "tuning": "tuning_seconds", "inference": "inference_seconds",
        "environment": "environment_seconds", "scoring": "scoring_seconds",
        "validation": "validation_seconds", "test": "test_seconds",
        "logging": "logging_seconds",
    }
    if phase not in phase_fields:
        raise ValueError(f"unsupported phase: {phase}")
    context.validate()
    result=run_isolated_command(command,output_dir=output_dir,timeout_seconds=timeout_seconds,cwd=cwd,env=env,gpu_device_index=gpu_device_index)
    phase_kwargs={phase_fields[phase]:result.wall_seconds}
    record=ResourceRecord(
        method_id=method_id,condition_id=context.condition_id,budget_mode=context.budget_mode,
        test_seed_block=context.test_seed_block,
        test_seed_manifest_sha256=context.test_seed_manifest_sha256,
        evaluation_world_manifest_sha256=context.evaluation_world_manifest_sha256,
        hardware_fingerprint=context.hardware_fingerprint,
        software_fingerprint=context.software_fingerprint,
        test_episodes=test_episodes,end_to_end_wall_seconds=result.wall_seconds,
        cpu_seconds=result.cpu_seconds,peak_rss_bytes=result.peak_rss_bytes,
        peak_gpu_memory_bytes=result.peak_gpu_memory_bytes,
        cpu_measurement_method=result.cpu_measurement_method,
        rss_measurement_method=result.rss_measurement_method,
        gpu_measurement_method=result.gpu_measurement_method,
        algorithm_seed=context.algorithm_seed,
        wallclock_measurement_method=context.wallclock_measurement_method,
        notes=(f"Isolated phase={phase}; CPU={result.cpu_measurement_method}; "
               f"RSS={result.rss_measurement_method}; GPU={result.gpu_measurement_method}. "
               f"{result.sampler_samples} process-tree samples. Sampled RSS is a sampled "
               "process-tree sum; ru_maxrss fallback is direct-child high-water RSS. "
               "CPU uses sampled process-tree cumulative CPU when psutil is available; "
               "otherwise RUSAGE_CHILDREN is direct-child CPU, not process-tree CPU. "
               "GPU values are sampled NVML allocations for matching process IDs; "
               "unavailable values remain None. Deliberately detached descendants may "
               "remain outside process-group cleanup."),
        **phase_kwargs)
    return result,record.validate()
