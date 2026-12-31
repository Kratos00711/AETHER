"""Run small development adapters and audit their actual completed phase records."""
import hashlib
import pytest
from aether_v6.comparator_eligibility_v714 import audit_lifecycle_phase_measurements
from aether_v6.baseline_instrumentation_v668 import ExecutionContext

H=lambda x: hashlib.sha256(x.encode()).hexdigest()


def test_bandit_runtime_record_has_required_phases():
    from aether_v6.bandit_pipeline_v681_v682 import run_bandit_comparator_episode
    _, assembled=run_bandit_comparator_episode(7,"greedy",arms=2,horizon=2)
    out=audit_lifecycle_phase_measurements("bandit",assembled.record)
    assert out["required_phases_complete"]


def test_voc_runtime_record_has_required_phases():
    from aether_v6.voc import GaussianBanditTree
    from aether_v6.voc_pipeline_v683_v684 import run_voc_comparator_episode
    tree=GaussianBanditTree(groups=((0,1),(2,3)),means=(.1,.2,.3,.4),variances=(.8,.7,.9,.6),noise_variance=.25)
    _,assembled=run_voc_comparator_episode(tree,1,kind="static",samples=16,seed=3)
    assert audit_lifecycle_phase_measurements("voc",assembled.record)["required_phases_complete"]


def test_bmps_runtime_record_has_required_phases():
    from aether_v6.bmps_pipeline_v691 import run_bmps_full_pipeline, _expected_test_manifest
    seed=17; n=2
    ctx=ExecutionContext("bmps-phase-smoke","equal_simulation","block",_expected_test_manifest(seed,n),H("world"),"hw","sw",seed)
    kwargs=dict(arms=2,cost=.02,seed=seed,horizon=3,bo_iterations=1,train_episodes=1,
      selection_top_k=1,selection_episodes=1,test_episodes=n,mc_samples=2,initial_random=1,ei_candidate_pool=4)
    _,assembled=run_bmps_full_pipeline(context=ctx,**kwargs)
    assert audit_lifecycle_phase_measurements("bmps",assembled.record)["required_phases_complete"]


class TinyMDP:
    def actions(self,state): return (0,1) if state<2 else ()
    def transitions(self,state,action): return [(1.0,float(action),state+1)]
    def terminal_value(self,state): return 0.0


def test_bamcp_and_uct_runtime_records_have_required_phases():
    from aether_v6.arena import StatefulSpec
    from aether_v6.search_pipeline_v687_v688 import run_bamcp_search_pipeline,run_uct_search_pipeline
    spec=StatefulSpec("phase-arena",3,((2.,2.),(2.,2.)))
    _,bamcp=run_bamcp_search_pipeline(spec,((0,0,0,0),0),3,simulations=4,seed=5,variant="arena")
    assert audit_lifecycle_phase_measurements("bamcp",bamcp.record)["required_phases_complete"]
    _,uct=run_uct_search_pipeline(TinyMDP(),0,2,simulations=4,seed=5,world_manifest={"name":"phase-mdp","states":[0,1,2]})
    assert audit_lifecycle_phase_measurements("uct",uct.record)["required_phases_complete"]


def test_exact_dp_runtime_record_has_required_phases():
    from aether_v6.advanced_baseline_pipeline_v692_v693 import run_exact_dp_decision_pipeline
    ctx=ExecutionContext("dp-phase-smoke","equal_simulation","block",H("seeds"),H("world"),"hw","sw",7)
    _,assembled=run_exact_dp_decision_pipeline(context=ctx,alpha=[1,1],beta=[1,1],cost=.02,horizon=3)
    assert audit_lifecycle_phase_measurements("exact_dp",assembled.record)["required_phases_complete"]


def test_dqn_runtime_record_has_required_phases():
    pytest.importorskip("torch")
    from aether_v6.bmps_dqn_v663 import BernoulliMetaDQN,DQNConfig
    from aether_v6.advanced_baseline_pipeline_v692_v693 import run_dqn_lifecycle_pipeline,seed_manifest_sha256
    episodes=2; eval_seed=13; seed=7
    cfg=DQNConfig(arms=2,horizon=3,hidden_sizes=(8,),replay_capacity=16,batch_size=2,warmup_steps=2,
      target_update_interval=2,epsilon_decay_steps=4,train_steps=4)
    agent=BernoulliMetaDQN(cfg,seed=seed,device="cpu")
    ctx=ExecutionContext("dqn-phase-smoke","equal_simulation","block",seed_manifest_sha256(eval_seed,episodes),H("world"),"cpu","sw",seed)
    _,assembled=run_dqn_lifecycle_pipeline(context=ctx,agent=agent,cost=.1,train_steps=4,test_episodes=episodes,evaluation_seed=eval_seed)
    assert audit_lifecycle_phase_measurements("dqn",assembled.record)["required_phases_complete"]
    phases=audit_lifecycle_phase_measurements("dqn",assembled.record)["phases"]
    assert phases["logging"]["status"]=="absent"
