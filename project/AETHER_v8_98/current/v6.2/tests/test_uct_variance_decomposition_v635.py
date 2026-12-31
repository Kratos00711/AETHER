import json
from pathlib import Path
import math


def test_v635_raw_experiment_has_balanced_nested_design():
    path = Path(__file__).resolve().parents[1] / 'results' / 'dev' / 'uct_variance_decomposition_v6_35.json'
    data = json.loads(path.read_text())
    assert data['experiment'] == 'uct_variance_decomposition_v6_35'
    assert data['classification'].startswith('development')
    assert data['design']['worlds_per_condition'] == 24
    assert data['design']['independent_search_replicates_per_world'] == 4
    assert len(data['candidate_records']) == 4608
    assert len(data['world_replicate_records']) == 1152
    assert len(data['summaries']) == 12
    assert len(data['policy_disagreement']) == 12


def test_v635_all_regret_and_disagreement_values_are_finite_and_bounded():
    path = Path(__file__).resolve().parents[1] / 'results' / 'dev' / 'uct_variance_decomposition_v6_35.json'
    data = json.loads(path.read_text())
    assert all(math.isfinite(r['policy_regret']) for r in data['candidate_records'])
    for row in data['policy_disagreement']:
        value = row['mean_pairwise_state_action_disagreement']
        assert 0.0 <= value <= 1.0
    for row in data['summaries']:
        assert row['n_worlds'] == 24
        assert row['replicates_per_world'] == 4
        assert row['mean_within_world_replicate_variance'] >= 0.0
