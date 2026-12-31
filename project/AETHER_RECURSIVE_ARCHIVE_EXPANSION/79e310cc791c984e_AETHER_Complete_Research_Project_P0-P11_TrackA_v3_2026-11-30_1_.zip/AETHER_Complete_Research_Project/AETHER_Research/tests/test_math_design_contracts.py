"""Mathematical-contract tests for the Phase 0 design, not TRIAGE implementation."""
import numpy as np
from math import erf, exp, pi, sqrt
from itertools import product

def normal_cdf(z): return 0.5*(1.0+erf(z/sqrt(2.0)))
def normal_pdf(z): return exp(-0.5*z*z)/sqrt(2.0*pi)
def kg_one_step(mean_gap,sigma):
    assert sigma>0
    z=-abs(mean_gap)/sigma
    return sigma*(z*normal_cdf(z)+normal_pdf(z))
def test_regret_decomposition_identity():
    theta=[(0.75,[3.0,0.0]),(0.25,[0.0,4.0])]
    qbar=[sum(p*q[a] for p,q in theta) for a in range(2)]
    evpi=sum(p*max(q) for p,q in theta)-max(qbar)
    chosen=1; rcomp=max(qbar)-qbar[chosen]
    assert abs((sum(p*max(q) for p,q in theta)-qbar[chosen])-(evpi+rcomp))<1e-12
def test_evpi_nonnegative_examples():
    examples=[[(.5,[1,0]),(.5,[0,1])],[(.8,[4,1]),(.2,[3,6])],[(1,[2,-1])]]
    for ex in examples:
        means=[sum(p*q[a] for p,q in ex) for a in range(len(ex[0][1]))]
        assert sum(p*max(q) for p,q in ex)-max(means)>=-1e-12
def safe_crr(r,e):
    if r < 0: raise ValueError("negative computational regret")
    return r/(r+max(0,e)) if r+max(0,e)>0 else 0.0
def test_crr_approved_operational_edge_convention():
    assert safe_crr(2,3)==.4
    assert safe_crr(0,0)==0.0 and safe_crr(1,-1)==1.0
    try: safe_crr(-1,2)
    except ValueError: pass
    else: raise AssertionError("negative computational regret must be rejected")
def test_noisy_max_proxy_fails_on_tied_true_actions():
    # E[max(Z1,Z2)] - max(E[Z1],E[Z2]) = 1/sqrt(pi), despite zero true selection regret.
    assert abs(1/sqrt(pi)-0.5641895835477563)<1e-12
    assert max([0.,0.])-0. == 0.
def test_algorithmic_selection_regret_target_is_zero_for_true_ties():
    # Exact enumeration of four equally likely planner outcomes; any selected action is tied.
    qbar=[7.0,7.0,7.0]
    selected=[0,1,2,0]
    rcomp_a=max(qbar)-sum(qbar[a] for a in selected)/len(selected)
    assert rcomp_a==0.0
def test_algorithmic_selection_regret_matches_selected_action_frequency():
    qbar=[4.0,2.0]
    selected=[0,1,1,1]
    rcomp_a=max(qbar)-sum(qbar[a] for a in selected)/len(selected)
    assert rcomp_a==1.5
def test_scalar_kg_absolute_gap_symmetry():
    assert abs(kg_one_step(2,1)-kg_one_step(-2,1))<1e-12
def test_scalar_kg_decreases_as_gap_grows():
    assert kg_one_step(0,1)>kg_one_step(1,1)>kg_one_step(3,1)>=0
def test_kg_at_zero_gap_formula():
    assert abs(kg_one_step(0,1.7)-1.7/sqrt(2*pi))<1e-12
def test_action_difference_variance_includes_covariance():
    var_a,var_b,cov=4.,9.,3.
    assert var_a+var_b-2*cov==7.
    assert var_a+var_b==13.
def test_t1_proposal_unapproved_and_contextual():
    import yaml
    cfg=yaml.safe_load((__import__('pathlib').Path(__file__).resolve().parents[1]/'configs/t1_proposal.yaml').read_text())
    assert cfg['status']=='proposal_pending_owner_approval'
    assert cfg['opponent_model']['representation']=='three_independent_contextual_dirichlet_rows'
    assert cfg['opponent_model']['latent_opponent_type_library']=='deferred_extension_not_primary_T1'
def test_state_count_bound_h8():
    # Number of nonnegative 9-entry count vectors with total <= 8 is C(17,9)=24310.
    from math import comb
    assert comb(17,9)==24310
    assert 3*comb(17,9)==72930


def test_rollout_table_supports_crn_ablation_and_is_seed_deterministic():
    from aether.envs import T1Config
    from aether.estimators.uncertainty import build_rollout_table

    cfg = T1Config(horizon=1, prior=(1.1, 1.0, 1.0))
    paired_a = build_rollout_table(cfg, n_models=16, n_rollouts=8, seed=71,
                                   common_random_numbers=True)
    paired_b = build_rollout_table(cfg, n_models=16, n_rollouts=8, seed=71,
                                   common_random_numbers=True)
    independent = build_rollout_table(cfg, n_models=16, n_rollouts=8, seed=71,
                                      common_random_numbers=False)
    assert paired_a.common_random_numbers is True
    assert independent.common_random_numbers is False
    assert np.array_equal(paired_a.rewards, paired_b.rewards)
    assert not np.array_equal(paired_a.rewards, independent.rewards)
    assert np.allclose(paired_a.covariance, np.swapaxes(paired_a.covariance, 1, 2))
    assert np.allclose(independent.covariance, np.swapaxes(independent.covariance, 1, 2))
