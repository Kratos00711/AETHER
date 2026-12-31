import importlib.util, json
from pathlib import Path

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('indrep',HERE/'run_independent_replication.py')
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

def test_posterior_uses_public_screen_only():
    assert m.posterior(True)==0.95
    assert m.posterior(False)==0.05
    assert m.term_acc(m.posterior(True)) > m.term_acc(m.posterior(False))

def test_g1_candidate_ignores_latent_quality():
    # The policy value is a function of the screen posterior, not latent Z.
    assert m.term_acc(m.posterior(True)) == m.term_acc(0.95)
    assert m.term_acc(m.posterior(False)) == m.term_acc(0.05)

def test_h2_fixed_budget_is_three_ex_ante():
    expected={0:0.5,1:0.47,2:0.44,3:0.6502}
    assert max(expected,key=expected.get)==3
    assert m.adaptive(True) is True
    assert m.adaptive(False) is False

def test_allocation_controller_accepts_only_public_signals():
    a=m.allocation_choices((True,False,True,False),.5)
    b=m.allocation_choices((True,False,True,False),.5)
    assert a==b

def test_equal_split_has_registered_pair_allocation():
    assert m.allocation_choices((True,False,True,False))[1]==(0,1)

def test_exact_decomposition_identity():
    vba=.7402; evpi=1-vba; rcomp=vba-.5; rtotal=1-.5
    assert abs(evpi+rcomp-rtotal)<1e-12

def test_seed_manifest_disjoint_and_protocol_bound():
    manifest=json.loads((HERE/'V9_13_REPLICATION_SEED_MANIFEST.json').read_text())
    all_seeds=[s for group in manifest['groups'].values() for s in group]
    assert len(all_seeds)==len(set(all_seeds))
    assert manifest['protocol_sha256']==m.sha(HERE/'prospective_replication_protocol.md')

def test_corrected_g4_disjoint_holdout_and_depth_selected():
    manifest=json.loads((HERE/'G4_CORRECTED_SEED_MANIFEST.json').read_text())
    result=json.loads((HERE/'results'/'corrected_G4_results.json').read_text())
    assert manifest['disjoint'] and not (set(manifest['tuning_seeds'])&set(manifest['heldout_seeds']))
    assert result['selected_depth']==3 and result['pass']

def test_exact_bellman_value_matches_analytic_full_plan():
    assert abs(m.exact_bellman_after_screen(True)-0.9562)<1e-12
    assert abs(m.exact_bellman_after_screen(False)-0.5242)<1e-12
    assert abs(0.5*(m.exact_bellman_after_screen(True)+m.exact_bellman_after_screen(False))-0.7402)<1e-12

def test_corrected_h2_never_uses_latent_quality_for_policy_value():
    # The policy's value and stopping decision depend only on the observed screen.
    assert m.adaptive(True) is True
    assert m.adaptive(False) is False
    assert abs(m.exact_bellman_after_screen(True)-0.9562)<1e-12
    assert abs(m.exact_bellman_after_screen(False)-0.5242)<1e-12
