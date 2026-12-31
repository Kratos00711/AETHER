"""Optional sampled process-tree RSS and NVML GPU-memory measurement.

psutil and pynvml are optional. Missing packages/devices yield None rather than
zero. RSS is the sum of resident memory for the sampled root process tree at
poll instants (a sampled peak, not an OS-exact high-water mark). GPU memory is
the sum of NVML-reported allocations for matching PIDs on one selected device.
"""
from __future__ import annotations

class ProcessTreeSampler:
    def __init__(self, *, gpu_device_index: int | None = None):
        try:
            import psutil
            self._psutil = psutil
        except Exception:
            self._psutil = None
        self._nvml = None
        self._device = None
        self.gpu_requested = gpu_device_index is not None
        self.gpu_available = False
        if gpu_device_index is not None:
            try:
                import pynvml
                pynvml.nvmlInit()
                self._nvml = pynvml
                self._device = pynvml.nvmlDeviceGetHandleByIndex(int(gpu_device_index))
                self.gpu_available = True
            except Exception:
                self._nvml = None
                self._device = None

        self.peak_rss_bytes: int | None = None
        self.peak_gpu_memory_bytes: int | None = None
        self.samples = 0
        # Track cumulative CPU by process identity (PID + creation time), taking
        # the maximum observed value so exited descendants remain represented.
        self._cpu_by_identity: dict[tuple[int, float], float] = {}
        self.peak_cpu_seconds: float | None = None

    def sample(self, root_pid: int) -> None:
        pids = {int(root_pid)}
        processes = []
        if self._psutil is not None:
            try:
                proc = self._psutil.Process(root_pid)
                processes = [proc] + proc.children(recursive=True)
                pids.update(int(x.pid) for x in processes)
            except self._psutil.Error:
                processes = []
            cpu_observed = False
            for process in processes:
                try:
                    identity = (int(process.pid), float(process.create_time()))
                    times = process.cpu_times()
                    cumulative = float(times.user + times.system)
                    previous = self._cpu_by_identity.get(identity, 0.0)
                    self._cpu_by_identity[identity] = max(previous, cumulative)
                    cpu_observed = True
                except self._psutil.Error:
                    continue
            if cpu_observed:
                total_cpu = sum(self._cpu_by_identity.values())
                self.peak_cpu_seconds = max(self.peak_cpu_seconds or 0.0, total_cpu)
            rss = 0
            found = False
            for pid in pids:
                try:
                    rss += int(self._psutil.Process(pid).memory_info().rss)
                    found = True
                except self._psutil.Error:
                    continue
            if found:
                self.peak_rss_bytes = max(self.peak_rss_bytes or 0, rss)
        if self._nvml is not None and self._device is not None:
            try:
                proc_rows = self._nvml.nvmlDeviceGetComputeRunningProcesses(self._device)
                used = 0
                found = False
                for row in proc_rows:
                    if int(row.pid) in pids:
                        value = getattr(row, "usedGpuMemory", None)
                        if value is not None and int(value) >= 0:
                            used += int(value)
                            found = True
                if found:
                    self.peak_gpu_memory_bytes = max(self.peak_gpu_memory_bytes or 0, used)
            except Exception:
                # NVML permissions, unsupported APIs, and device loss are
                # measurement unavailability, never a measured zero.
                pass
        self.samples += 1

    def close(self) -> None:
        if self._nvml is not None:
            try:
                self._nvml.nvmlShutdown()
            except Exception:
                pass
            self._nvml = None

    @property
    def rss_method(self) -> str:
        return "psutil_sampled_process_tree_sum" if self._psutil is not None else "unavailable"

    @property
    def cpu_method(self) -> str:
        return "psutil_sampled_process_tree_cpu" if self.peak_cpu_seconds is not None else "unavailable"

    @property
    def gpu_method(self) -> str:
        if not self.gpu_requested:
            return "not_requested"
        return "nvml_sampled_matching_processes" if self.gpu_available else "unavailable"
