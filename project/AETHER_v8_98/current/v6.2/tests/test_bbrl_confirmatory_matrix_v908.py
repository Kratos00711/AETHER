import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BBRL = ROOT / 'external_evidence' / 'BBRL'
EVIDENCE = BBRL / 'confirmatory_protocol_v908'
PLAN = json.loads((EVIDENCE / 'V9_08_CONFIRMATORY_MATRIX.json').read_text())


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def test_matrix_has_twelve_conditions():
    assert PLAN['condition_count'] == 12
    assert len(PLAN['conditions']) == 12


def test_matrix_covers_all_benchmarks_algorithms_priors():
    assert {x['environment'] for x in PLAN['conditions']} == {'GC', 'GDL', 'Grid'}
    assert {x['algorithm'] for x in PLAN['conditions']} == {'BEBAgent', 'BFS3Agent'}
    assert {x['prior'] for x in PLAN['conditions']} == {'accurate', 'inaccurate'}


def test_each_condition_uses_500_mdp_experiment():
    assert all(x['test_mdp_count'] == 500 for x in PLAN['conditions'])


def test_each_pair_shares_test_input_and_seeds():
    groups = {}
    for item in PLAN['conditions']:
        groups.setdefault(item['pair_id'], []).append(item)
    assert len(groups) == 6
    for pair in groups.values():
        assert len(pair) == 2
        assert {x['prior'] for x in pair} == {'accurate', 'inaccurate'}
        assert len({x['test_experiment_sha256'] for x in pair}) == 1
        assert len({x['offline_seed'] for x in pair}) == 1
        assert len({x['run_seed'] for x in pair}) == 1
        assert len({x['prior_sha256'] for x in pair}) == 2


def test_all_test_experiment_hashes_revalidate():
    for item in PLAN['conditions']:
        p = BBRL / item['test_experiment_path']
        assert p.exists()
        assert sha(p) == item['test_experiment_sha256']


def test_all_prior_hashes_revalidate():
    for item in PLAN['conditions']:
        p = BBRL / item['prior_path']
        assert p.exists()
        assert sha(p) == item['prior_sha256']


def test_execution_order_is_complete_and_unique():
    ids = {x['condition_id'] for x in PLAN['conditions']}
    assert len(PLAN['execution_order']) == 12
    assert set(PLAN['execution_order']) == ids


def test_matrix_remains_planned_not_executed():
    assert PLAN['status'] == 'PLANNED_NOT_EXECUTED'
    assert all(x['status'] == 'PLANNED_NOT_EXECUTED' for x in PLAN['conditions'])
