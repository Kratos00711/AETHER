import json
from pathlib import Path
from aether_v6.bmps_decision_stability_v924 import audit_decision_stability


def test_expanded_stability_result_is_reproducible_and_grid_complete():
    kw=dict(states=[{'name':'s','alpha':[1,1],'beta':[1,1]}],
            costs=(0.01,),horizons=(2,5),sample_sizes=(128,512),
            replicates=4,seed=93302,legacy_rng_mode="historical_compatibility")
    a=audit_decision_stability(**kw)
    b=audit_decision_stability(**kw)
    assert a == b
    assert len(a['rows']) == 4
    assert all(row['replicates'] == 4 for row in a['rows'])
    assert all(abs(sum(row['action_frequencies'].values())-1)<1e-12 for row in a['rows'])


def test_v933_artifacts_do_not_claim_confirmatory_authorization():
    root=Path(__file__).resolve().parents[1]
    p=root/'publication'/'v9_33_bmps_mc_stability'/'V9_33_MANIFEST.json'
    data=json.loads(p.read_text())
    assert data['classification']=='development_only'
    assert data['confirmatory_seeds_generated'] is False
    assert data['stage3_authorized'] is False
