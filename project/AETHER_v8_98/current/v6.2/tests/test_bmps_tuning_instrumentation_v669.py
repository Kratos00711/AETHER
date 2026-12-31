import hashlib
from aether_v6.baseline_instrumentation_v668 import ExecutionContext
from aether_v6.bmps_tuning_instrumentation_v669 import measure_bmps_bo_tuning, measure_bmps_budget_protocol

H1=hashlib.sha256(b"seed-v669").hexdigest(); H2=hashlib.sha256(b"world-v669").hexdigest()
CTX=ExecutionContext("bmps-smoke","equal_simulation","block-v669",H1,H2,"cpu-test","py-test",41)


def test_bo_tuning_counts_objective_calls_and_episode_work():
    result,record=measure_bmps_bo_tuning([101,102],context=CTX,arms=2,horizon=4,
                                         cost=.5,iterations=2,mc_samples=8)
    assert result["trials"]==2
    assert record.gp_objective_evaluations==2
    assert record.candidate_validation_episodes==4
    assert record.test_episodes is None
    assert record.inference_actions>=4
    assert record.posterior_mc_draws>=record.inference_actions*2*8
    assert record.native_work_unit=="bmps_posterior_arm_draws"
    assert record.native_work_count==record.posterior_mc_draws
    assert record.tuning_seconds>0


def test_budget_protocol_separates_train_validation_and_test_episodes():
    import numpy as np, json
    from dataclasses import replace
    from aether_v6.baseline_instrumentation_v668 import canonical_fingerprint
    test_rng=np.random.default_rng(np.random.SeedSequence(41).spawn(4)[3])
    test_seeds=[int(x) for x in test_rng.integers(0,2**32,size=2,dtype=np.uint32)]
    test_hash=__import__('hashlib').sha256(json.dumps(test_seeds,separators=(",",":")).encode()).hexdigest()
    ctx=replace(CTX,test_seed_manifest_sha256=test_hash)
    result,record=measure_bmps_budget_protocol(
        context=ctx,arms=2,cost=.5,seed=41,horizon=4,bo_iterations=2,
        train_episodes=2,selection_top_k=1,selection_episodes=2,
        test_episodes=2,mc_samples=8,initial_random=2,selection_budget_mode="per_candidate")
    assert result["budgets"]["train_episodes_per_iteration"]==2
    assert record.training_episodes==4
    assert record.candidate_validation_episodes==2
    assert record.test_episodes==2
    assert record.gp_objective_evaluations==2
    assert record.training_seconds>=0
    assert record.validation_seconds>=0 and record.test_seconds>=0
    assert record.scoring_seconds is None
    assert record.tuning_seconds>=0
    assert record.training_seconds + record.validation_seconds + record.test_seconds + record.tuning_seconds <= record.end_to_end_wall_seconds + 1e-5
    assert record.posterior_mc_draws>0
    assert record.native_work_unit=="bmps_posterior_arm_draws"
    assert record.native_work_count==record.posterior_mc_draws
    assert record.inference_actions>0


def test_budget_protocol_rejects_seed_context_mismatch():
    import pytest
    with pytest.raises(ValueError,match="algorithm_seed"):
        measure_bmps_budget_protocol(context=CTX,arms=2,cost=.5,seed=42,horizon=4,
            bo_iterations=2,train_episodes=1,selection_top_k=1,selection_episodes=1,
            test_episodes=1,mc_samples=8,initial_random=2)

def test_budget_protocol_rejects_boolean_budget_before_casting():
    import pytest
    with pytest.raises(ValueError,match="bo_iterations"):
        measure_bmps_budget_protocol(context=CTX,arms=2,cost=.5,seed=41,horizon=4,
            bo_iterations=True,train_episodes=1,selection_top_k=1,selection_episodes=1,
            test_episodes=1,mc_samples=8,initial_random=1)


def test_budget_protocol_rejects_heldout_manifest_mismatch():
    import pytest
    with pytest.raises(ValueError,match="test_seed_manifest_sha256"):
        measure_bmps_budget_protocol(context=CTX,arms=2,cost=.5,seed=41,horizon=4,
            bo_iterations=2,train_episodes=1,selection_top_k=1,selection_episodes=1,
            test_episodes=1,mc_samples=8,initial_random=2)
