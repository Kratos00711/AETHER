import json
from pathlib import Path

RESULT = Path(__file__).resolve().parents[1] / 'results/dev/uct_policy_observability_audit_v6_38.json'

def test_policy_observability_output_cardinality_and_schema():
    d=json.loads(RESULT.read_text())
    assert len(d['candidate_records']) == 18432
    assert len(d['policy_map_records']) == 18432
    assert len(d['world_condition_records']) == 48*2*2*3
    assert len(d['joint_relationships']) == 12
    for p in d['policy_map_records']:
        assert set(p['policy'].values()) <= {'LEFT','RIGHT'}
        assert p['leaf_key'][1] in {'LEFT','RIGHT'}
        assert len(p['policy']) > 0

def test_joint_relationships_are_world_clustered_and_bounded():
    d=json.loads(RESULT.read_text())
    for r in d['joint_relationships']:
        assert r['n_independent_worlds'] == 48
        lo,hi=r['pearson_r_world_bootstrap_95pct_ci']
        assert -1 <= lo <= hi <= 1
        assert r['interpretation'].startswith('exploratory association')

def test_every_world_condition_has_eight_replicates():
    d=json.loads(RESULT.read_text())
    counts={}
    for r in d['world_replicate_records']:
        k=(r['depth'],r['reward_model'],r['world_index'],r['exploration'])
        counts[k]=counts.get(k,0)+1
    assert len(counts)==48*2*2*3
    assert set(counts.values())=={8}
