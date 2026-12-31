import json
from pathlib import Path
import numpy as np
from aether_v6.bandit_tree import BanditTreeConfig, StochasticBanditTree
from experiments.uct_oracle_action_quality_audit_v647 import exact_oracle, occupancy_and_quality


def test_exact_oracle_policy_selects_maximum_action_value():
    env=StochasticBanditTree(BanditTreeConfig(depth=3),np.array([.1,.2,.3,.4,.5,.6,.7,.9]))
    oracle,gaps,_,q=exact_oracle(env)
    for s,a in oracle.items():
        assert a in ('LEFT','RIGHT')
        assert q(s,a) >= q(s,'RIGHT' if a=='LEFT' else 'LEFT')-1e-14
        assert gaps[s] >= -1e-14


def test_oracle_policy_has_zero_visited_mismatch_and_zero_regret_decomposition():
    env=StochasticBanditTree(BanditTreeConfig(depth=3),np.array([.1,.2,.3,.4,.5,.6,.7,.9]))
    oracle,gaps,_,_=exact_oracle(env)
    leaf=('0','LEFT')
    visited=['00','01']
    q=occupancy_and_quality(env,leaf,oracle,oracle,gaps,visited)
    assert q['visited_state_oracle_mismatch_fraction']==0.0
    assert q['occupancy_weighted_bellman_gap_regret'] < 1e-14


def test_bellman_gap_decomposition_matches_exact_frozen_policy_regret():
    env=StochasticBanditTree(BanditTreeConfig(depth=3),np.array([.1,.2,.3,.4,.5,.6,.7,.9]))
    oracle,gaps,_,_=exact_oracle(env)
    bad={s:('RIGHT' if a=='LEFT' else 'LEFT') for s,a in oracle.items()}
    from aether_v6.budgeted_frozen_policy import exact_frozen_policy_value
    for leaf in [('0','LEFT'),('0','RIGHT'),('1','LEFT'),('1','RIGHT')]:
        qstar=env.leaf_state_action_values(1)[leaf]
        regret=qstar-exact_frozen_policy_value(env,leaf,bad)
        visited=[s for s in bad if len(s)>1 and s.startswith(leaf[0])]
        audit=occupancy_and_quality(env,leaf,bad,oracle,gaps,visited)
        assert abs(regret-audit['occupancy_weighted_bellman_gap_regret']) < 1e-12


def test_v647_result_has_all_cells_and_exact_identity():
    p=Path(__file__).resolve().parents[1]/'results/dev/uct_oracle_action_quality_v6_47.json'
    d=json.loads(p.read_text())
    assert len(d['condition_results'])==12
    assert d['validation']['checkpoint_units']==1152
    assert d['validation']['max_abs_bellman_decomposition_error'] < 1e-12
    for r in d['condition_results']:
        ci=r['disagreement_predicting_oracle_mismatch']['coefficient_intervals']['peer_disagreement']
        assert ci[0] > 0
        ci2=r['oracle_mismatch_predicting_regret']['coefficient_intervals']['oracle_action_mismatch']
        assert ci2[0] > 0
