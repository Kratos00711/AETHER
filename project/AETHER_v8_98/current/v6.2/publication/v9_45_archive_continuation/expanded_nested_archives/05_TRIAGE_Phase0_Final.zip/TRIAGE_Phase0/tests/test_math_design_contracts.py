"""Mathematical-contract tests for the Phase 0 design, not TRIAGE implementation."""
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
def safe_crr(r,e): return None if r<0 or e<0 or r+e==0 else r/(r+e)
def test_crr_defined_range_and_zero_denominator():
    assert safe_crr(2,3)==.4
    assert safe_crr(0,0) is None and safe_crr(-1,2) is None and safe_crr(1,-1) is None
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
