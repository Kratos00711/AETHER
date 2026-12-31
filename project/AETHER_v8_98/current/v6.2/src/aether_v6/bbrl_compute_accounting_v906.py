"""Evidence-aware compute/resource accounting contract for native BBRL (v9.06).

External wall/CPU/RSS measurements are reportable resources. They are not
algorithm-independent counts of planning work. Missing native counters remain
null; no proxy is silently promoted to a shared work unit.
"""
from __future__ import annotations
from dataclasses import asdict, dataclass
import hashlib, json, math
from pathlib import Path
from typing import Any

SCHEMA = "aether.bbrl_compute_accounting.v906"
ALGORITHMS = {"BEBAgent", "BFS3Agent"}


def sha256_file(path: str | Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _finite_nonnegative(value: Any, name: str) -> float | None:
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
        raise ValueError(f"{name} must be a finite non-negative number or None")
    return float(value)


@dataclass(frozen=True)
class ResourceRecord:
    condition_id: str
    algorithm: str
    wall_seconds: float | None
    cpu_seconds: float | None
    sampled_peak_rss_bytes: int | None
    rss_samples: int
    cpu_method: str
    rss_method: str
    native_work_counter: int | None = None
    native_work_counter_name: str | None = None
    native_work_counter_scope: str | None = None
    episodes: int | None = None
    decisions: int | None = None
    input_sha256: str | None = None
    output_sha256: str | None = None

    def validate(self) -> None:
        if not self.condition_id or self.algorithm not in ALGORITHMS:
            raise ValueError("condition_id and supported algorithm are required")
        _finite_nonnegative(self.wall_seconds, "wall_seconds")
        _finite_nonnegative(self.cpu_seconds, "cpu_seconds")
        if self.sampled_peak_rss_bytes is not None and (isinstance(self.sampled_peak_rss_bytes, bool) or not isinstance(self.sampled_peak_rss_bytes, int) or self.sampled_peak_rss_bytes < 0):
            raise ValueError("sampled_peak_rss_bytes must be a non-negative integer or None")
        if isinstance(self.rss_samples, bool) or not isinstance(self.rss_samples, int) or self.rss_samples < 0:
            raise ValueError("rss_samples must be a non-negative integer")
        for name in ("episodes", "decisions", "native_work_counter"):
            value = getattr(self, name)
            if value is not None and (isinstance(value, bool) or not isinstance(value, int) or value < 0):
                raise ValueError(f"{name} must be a non-negative integer or None")
        for name in ("input_sha256", "output_sha256"):
            value = getattr(self, name)
            if value is not None and (len(value) != 64 or any(c not in "0123456789abcdef" for c in value)):
                raise ValueError(f"{name} must be lowercase SHA-256 or None")
        if self.native_work_counter is None and (self.native_work_counter_name is not None or self.native_work_counter_scope is not None):
            raise ValueError("counter metadata cannot be asserted when counter value is absent")
        if self.native_work_counter is not None and (not self.native_work_counter_name or not self.native_work_counter_scope):
            raise ValueError("native counter requires name and scope")
        if self.rss_samples == 0 and self.sampled_peak_rss_bytes is not None:
            raise ValueError("RSS value cannot exist without samples")

    def normalized(self) -> dict[str, Any]:
        self.validate()
        row = asdict(self)
        row["wall_seconds_per_episode"] = self.wall_seconds / self.episodes if self.wall_seconds is not None and self.episodes else None
        row["cpu_seconds_per_episode"] = self.cpu_seconds / self.episodes if self.cpu_seconds is not None and self.episodes else None
        row["wall_seconds_per_decision"] = self.wall_seconds / self.decisions if self.wall_seconds is not None and self.decisions else None
        row["cpu_seconds_per_decision"] = self.cpu_seconds / self.decisions if self.cpu_seconds is not None and self.decisions else None
        return row


def bfs3_configured_structure(*, K: int, C: int, D: int, actions: int) -> dict[str, int | str]:
    """Expose source-derived configured loop structure, never measured work.

    BFS3Agent sets N=max(1,int(K/C)); SelectAction loops actions and C samples;
    FSSS loops N rollouts, each recursion is bounded by D. This is a structural
    upper bound per decision, not an observed count of backups/transitions.
    """
    vals = {"K": K, "C": C, "D": D, "actions": actions}
    if any(isinstance(v, bool) or not isinstance(v, int) or v <= 0 for v in vals.values()):
        raise ValueError("K, C, D, and actions must be positive integers")
    N = max(1, int(K / C))
    return {"N_rollouts_per_FSSS": N, "transition_samples_per_decision_configured": actions * C,
            "rollout_depth_limit": D, "rollout_steps_upper_bound_per_decision": actions * C * N * D,
            "status": "source_derived_structural_bound_not_measured_work"}


def comparison_admission(records: list[ResourceRecord]) -> dict[str, Any]:
    if not records:
        raise ValueError("at least one resource record is required")
    for r in records:
        r.validate()
    algorithms = {r.algorithm for r in records}
    counters_present = all(r.native_work_counter is not None for r in records)
    counter_contracts = {(r.native_work_counter_name, r.native_work_counter_scope) for r in records}
    shared_counter = counters_present and len(counter_contracts) == 1
    return {
        "schema": SCHEMA,
        "external_resource_comparison": "admissible_with_method_and_sampling_caveats" if all(r.wall_seconds is not None and r.cpu_seconds is not None for r in records) else "partial_or_unavailable",
        "shared_native_work_counter": shared_counter,
        "compute_normalized_comparison": "admitted" if shared_counter else "REJECTED_NO_SHARED_NATIVE_WORK_COUNTER",
        "algorithms_present": sorted(algorithms),
        "records": [r.normalized() for r in records],
        "limitations": ["wall time and CPU time are resource outcomes, not algorithm-independent work units",
                       "sampled RSS is a polling-based process-tree estimate, not an OS-exact high-water mark",
                       "configured BFS3 loop bounds are not measured operation counts",
                       "BEB value-iteration convergence work is data-dependent and no shared native counter is emitted"],
    }


def write_report(path: str | Path, payload: dict[str, Any]) -> str:
    raw = json.dumps(payload, sort_keys=True, indent=2).encode()
    target = Path(path); target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_suffix(target.suffix + ".tmp")
    tmp.write_bytes(raw); tmp.replace(target)
    return hashlib.sha256(raw).hexdigest()
