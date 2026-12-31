"""Hook-based BMPS full protocol integration with the v6.80 pipeline recorder.

Unlike v6.69 instrumentation, this adapter injects an episode runner and phase
executor; it does not patch module globals and supports independent concurrent
calls provided callers use independent contexts and resources.
"""
from __future__ import annotations

from collections import Counter
import hashlib
import json
import numpy as np

from .baseline_instrumentation_v668 import ExecutionContext
from .bmps_resource_accounting_v664 import ResourceRecord
from .pipeline_assembly_v678 import PipelineRecorder


def _expected_test_manifest(seed: int, n: int) -> str:
    root = np.random.SeedSequence(int(seed))
    test_rng = np.random.default_rng(root.spawn(4)[3])
    values = [int(x) for x in test_rng.integers(0, 2**32, size=n, dtype=np.uint32)]
    return hashlib.sha256(json.dumps(values, separators=(",", ":")).encode()).hexdigest()


def run_bmps_full_pipeline(*, context: ExecutionContext, evaluation_contract=None,
                           evaluation_method_id: str | None = None,
                           execution_stage: str = "development", **kwargs):
    """Run one budget-separated BMPS protocol and return (result, assembled).

    Phase timers wrap the actual proposal, training, shortlist validation and
    held-out test calls. Counters are collected from each real episode return.
    The selected shortlist budget interpretation remains an explicit variant.
    """
    from .evaluation_entrypoint_guard_v721 import preflight_entrypoint
    preflight_entrypoint(evaluation_contract=evaluation_contract,
        evaluation_method_id=evaluation_method_id, execution_stage=execution_stage)
    context.validate()
    from . import bmps_protocol
    if "seed" not in kwargs or "arms" not in kwargs:
        raise ValueError("arms and seed are required")
    seed = kwargs["seed"]
    if isinstance(seed, (bool, np.bool_)) or not isinstance(seed, (int, np.integer)) or int(seed) != context.algorithm_seed:
        raise ValueError("protocol seed must match context.algorithm_seed")
    test_n = kwargs.get("test_episodes", 2000)
    if context.test_seed_manifest_sha256 != _expected_test_manifest(int(seed), int(test_n)):
        raise ValueError("context test seed manifest does not match protocol test stream")

    arms = kwargs["arms"]
    mc_samples = kwargs.get("mc_samples", 3000)
    recorder = PipelineRecorder(method_id="bmps_multi_budget_protocol", context=context)
    totals = Counter()

    def episode_runner(*args, **kw):
        out = bmps_protocol.run_bmps_multi_episode(*args, **kw)
        if not isinstance(out, tuple) or len(out) < 2:
            raise RuntimeError("BMPS episode runner returned an unexpected result shape")
        computations = out[1]
        if isinstance(computations, (bool, np.bool_)) or not isinstance(computations, (int, np.integer)) or int(computations) < 0:
            raise RuntimeError("BMPS computation count must be a non-negative integer")
        decisions = int(computations) + 1
        totals["episodes"] += 1
        totals["computations"] += int(computations)
        totals["decisions"] += decisions
        totals["posterior_mc_draws"] += decisions * int(mc_samples) * int(arms)
        return out

    # Test-phase counts are finalized after execution; the recorder's call
    # interface measures counters before the result returns, so use a local
    # wrapper that computes exact per-test-episode draws from the protocol budget.
    # The native count includes all episodes, and is attached once at the test phase.
    train_total = int(kwargs.get("bo_iterations", 10)) * int(kwargs.get("train_episodes", 1000))
    top_k = int(kwargs.get("selection_top_k", 5))
    selection_input = int(kwargs.get("selection_episodes", 5000))
    selection_per = selection_input // top_k if kwargs.get("selection_budget_mode", "per_candidate") == "pooled_total" else selection_input
    expected_total_episodes = train_total + top_k * selection_per + int(test_n)

    def phase_runner(name, call):
        if name == "training":
            return recorder.run_phase(name, call, counts={
                "training_episodes": int(kwargs.get("train_episodes", 1000)),
                "candidate_validation_episodes": 0,
            })
        if name == "validation":
            return recorder.run_phase(name, call, counts={
                "training_episodes": 0,
                "candidate_validation_episodes": selection_per,
            })
        if name == "test":
            return recorder.run_phase(name, call, test_episodes=int(test_n),
                counts=lambda: {"training_episodes": 0, "candidate_validation_episodes": 0,
                                "posterior_mc_draws": int(totals["posterior_mc_draws"]),
                                "inference_actions": int(totals["decisions"])},
                native_work_unit="bmps_posterior_arm_draws",
                native_work_count=lambda: int(totals["posterior_mc_draws"]),
                notes="Native posterior arm draws measured from actual episode computation counters.")
        return recorder.run_phase(name, call, counts={
            "training_episodes": 0, "candidate_validation_episodes": 0,
        })

    call_kwargs = dict(kwargs, episode_runner=episode_runner, phase_runner=phase_runner)
    # This adapter is retained for historical deterministic pipeline replay.
    # Keep that opt-in explicit at the protocol boundary; manifest-bound calls
    # must provide their own bindings and must not be mixed with this flag.
    if call_kwargs.get("manifest_rng_bindings") is None:
        call_kwargs.setdefault("legacy_rng_mode", "historical_compatibility")
    result = bmps_protocol.run_bmps_multi_paper_protocol(**call_kwargs)
    if totals["episodes"] != expected_total_episodes:
        raise RuntimeError(f"observed {totals['episodes']} episodes, expected {expected_total_episodes}")
    assembled = recorder.finish(
        required_phases=("tuning", "training", "validation", "test"),
        additive_count_fields=("training_episodes", "candidate_validation_episodes"),
        single_phase_count_fields=("test_episodes", "posterior_mc_draws", "inference_actions", "native_work_count"),
        required_resource_fields=("training_episodes", "candidate_validation_episodes", "test_episodes",
                                  "posterior_mc_draws", "inference_actions", "end_to_end_wall_seconds",
                                  "native_work_unit", "native_work_count"),
    )
    if evaluation_contract is not None:
        from .comparator_panel_audit_v727 import audit_contract_record
        audit_contract_record(evaluation_contract, assembled.record)
    return result, assembled
