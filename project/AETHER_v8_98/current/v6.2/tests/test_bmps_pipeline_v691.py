import hashlib, json
import numpy as np
import pytest

from aether_v6.baseline_instrumentation_v668 import ExecutionContext
from aether_v6.bmps_pipeline_v691 import run_bmps_full_pipeline, _expected_test_manifest


def context(seed=17, test_n=2):
    return ExecutionContext(
        condition_id="bmps-smoke", budget_mode="equal_simulation", test_seed_block="test-block",
        test_seed_manifest_sha256=_expected_test_manifest(seed, test_n),
        evaluation_world_manifest_sha256="a" * 64, hardware_fingerprint="hw", software_fingerprint="sw",
        algorithm_seed=seed,
    )


def kwargs(seed=17):
    return dict(arms=2, cost=0.02, seed=seed, legacy_rng_mode="historical_compatibility", horizon=3, bo_iterations=2,
                train_episodes=2, selection_top_k=1, selection_episodes=2,
                test_episodes=2, mc_samples=2, initial_random=2, ei_candidate_pool=8)


def test_full_pipeline_records_real_separated_phases_and_counts():
    result, assembled = run_bmps_full_pipeline(context=context(), **kwargs())
    rec = assembled.record
    assert result["classification"] == "development_replication_not_confirmatory"
    assert {p.name for p in assembled.phases} == {"training", "tuning", "validation", "test"}
    assert rec.training_episodes == 4
    assert rec.candidate_validation_episodes == 2
    assert rec.test_episodes == 2
    assert rec.posterior_mc_draws == rec.native_work_count
    assert rec.inference_actions > 0
    assert [event.phase_name for event in assembled.phase_events] == [phase.name for phase in assembled.phases]
    assert len(assembled.phase_events) > 4  # repeated BMPS proposal/training stages remain distinct events
    assert [event.invocation_index for event in assembled.phase_events] == list(range(len(assembled.phase_events)))
    assert all(event.status == "completed" for event in assembled.phase_events)
    assert rec.phase_event_trace_sha256 == assembled.phase_event_trace_sha256
    assert rec.phase_event_trace_json is not None
    assert rec.end_to_end_wall_seconds >= sum(
        getattr(rec, f) or 0 for f in ("training_seconds", "tuning_seconds", "validation_seconds", "test_seconds")
    )


def test_context_seed_manifest_mismatch_fails_before_run():
    bad = context()
    bad = ExecutionContext(**{**bad.__dict__, "test_seed_manifest_sha256": "b" * 64})
    with pytest.raises(ValueError, match="test seed manifest"):
        run_bmps_full_pipeline(context=bad, **kwargs())


def test_runner_hooks_do_not_mutate_protocol_module_globals():
    from aether_v6 import bmps_protocol
    original = bmps_protocol.run_bmps_multi_episode
    run_bmps_full_pipeline(context=context(), **kwargs())
    assert bmps_protocol.run_bmps_multi_episode is original


def test_protocol_accepts_injected_episode_runner():
    from aether_v6 import bmps_protocol
    calls = []
    def runner(*args, **kw):
        calls.append(args[0])
        return bmps_protocol.run_bmps_multi_episode(*args, **kw)
    out = bmps_protocol.run_bmps_multi_paper_protocol(**kwargs(), episode_runner=runner)
    assert out["classification"] == "development_replication_not_confirmatory"
    assert len(calls) == 2 * 2 + 1 * 2 + 2


def test_independent_pipeline_calls_can_run_concurrently_without_shared_patch_state():
    from concurrent.futures import ThreadPoolExecutor
    from aether_v6 import bmps_protocol
    original = bmps_protocol.run_bmps_multi_episode
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(run_bmps_full_pipeline, context=context(), **kwargs()) for _ in range(2)]
        results = [f.result() for f in futures]
    assert all(x[1].record.test_episodes == 2 for x in results)
    assert bmps_protocol.run_bmps_multi_episode is original
