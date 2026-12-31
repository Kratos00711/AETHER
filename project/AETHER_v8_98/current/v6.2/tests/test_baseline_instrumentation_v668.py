import hashlib
import numpy as np
import pytest
from aether_v6.baseline_instrumentation_v668 import (
    ExecutionContext, canonical_fingerprint, measure_bandit_decision,
    measure_bmps_multi_decision, measure_exact_dp, measure_bmps_episode,
)

H1=hashlib.sha256(b"seed manifest").hexdigest()
H2=hashlib.sha256(b"world manifest").hexdigest()
CTX=ExecutionContext("cond-A","equal_simulation","block-1",H1,H2,
                     "cpu-test-host","python-test-env",17)


def test_context_requires_exact_manifest_digests():
    with pytest.raises(ValueError):
        ExecutionContext("c","equal_simulation","b","bad",H2,"h","s").validate()


def test_canonical_manifest_fingerprint_stable():
    assert canonical_fingerprint({"b":2,"a":1}) == canonical_fingerprint({"a":1,"b":2})


@pytest.mark.parametrize("method,expected",[("greedy",0),("kg",0),("thompson",2),("ids",40),("vids",40)])
def test_bandit_decision_counts_posterior_variates(method,expected):
    _,r=measure_bandit_decision(method,[2.,3.],[2.,2.],context=CTX,ids_samples=20)
    assert r.posterior_mc_draws==expected
    assert r.inference_actions==1 and r.test_episodes is None
    assert r.native_work_unit is not None and r.native_work_count > 0
    assert r.peak_rss_bytes is None


def test_bmps_multi_decision_counts_scalar_beta_variates():
    _,r=measure_bmps_multi_decision([1.,1.],[1.,1.],.01,[.4,.3,.3,2.],
                                     context=CTX,mc_samples=25,horizon=5)
    assert r.posterior_mc_draws==50
    assert r.inference_actions==1 and r.test_episodes is None


def test_exact_dp_records_actual_cache_state_count():
    result,r=measure_exact_dp([1,1],[1,1],.01,4,context=CTX)
    assert r.dp_states_expanded==result["states"]
    assert r.inference_actions==0 and r.test_episodes is None


def test_bmps_episode_records_computation_and_stop_decisions():
    ctx=ExecutionContext("cond-A","equal_simulation","block-1",H1,H2,"cpu-test-host","python-test-env",9)
    _,r=measure_bmps_episode(9,[.34,.33,.33,4.],context=ctx,arms=2,horizon=4,
                             cost=10.,mc_samples=10)
    assert r.inference_actions==1  # immediate STOP
    assert r.posterior_mc_draws==20


def test_measurement_requires_same_seed_and_world_identity_format():
    bad=ExecutionContext("c","equal_simulation","b",H1,H2,"h","s")
    _,r=measure_bandit_decision("greedy",[1,1],[1,1],context=bad)
    assert r.test_seed_manifest_sha256==H1
    assert r.evaluation_world_manifest_sha256==H2


def test_dqn_training_and_evaluation_adapters_use_agent_counters():
    torch = pytest.importorskip("torch")
    from aether_v6.bmps_dqn_v663 import BernoulliMetaDQN, DQNConfig
    from aether_v6.baseline_instrumentation_v668 import measure_dqn_train, measure_dqn_evaluation
    cfg=DQNConfig(arms=2,horizon=4,hidden_sizes=(8,),replay_capacity=32,
                  batch_size=2,warmup_steps=2,target_update_interval=2,
                  epsilon_decay_steps=10,train_steps=6)
    agent=BernoulliMetaDQN(cfg,seed=3,device="cpu")
    dqn_ctx=ExecutionContext("cond-A","equal_simulation","block-1",H1,H2,
                             "cpu-test-host","python-test-env",3)
    train,rt=measure_dqn_train(agent,cost=.1,context=dqn_ctx,steps=6)
    assert rt.training_env_steps==train["steps_executed"]==6
    assert rt.training_episodes==train["episodes_completed"]
    assert rt.test_episodes is None and rt.inference_actions==0
    ev,re=measure_dqn_evaluation(agent,cost=.1,episodes=3,seed=4,context=dqn_ctx)
    assert re.test_episodes==3
    assert re.inference_actions==sum(ev["computations"])+3


def test_unmeasured_counters_remain_unknown_not_zero():
    _,r=measure_bandit_decision("greedy",[2.,3.],[2.,2.],context=CTX)
    assert r.posterior_mc_draws == 0  # measured: greedy uses no posterior MC draws
    assert r.training_env_steps is None  # not measured / not applicable to this call
    assert r.gpu_seconds is None and r.peak_rss_bytes is None


def test_native_units_are_identity_bound_and_not_relabelable():
    from dataclasses import replace
    _,r=measure_bandit_decision("ids",[2.,3.],[2.,2.],context=CTX,ids_samples=20)
    with pytest.raises(ValueError):
        replace(r,native_work_unit="kg_exact_arm_evaluations").validate()


def test_kg_uses_exact_arm_evaluation_unit_not_mc_draw_unit():
    _,r=measure_bandit_decision("kg",[2.,3.],[2.,2.],context=CTX)
    assert r.posterior_mc_draws == 0
    assert r.native_work_unit == "kg_exact_arm_evaluations"
    assert r.native_work_count == 2
