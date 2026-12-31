import hashlib,json
from pathlib import Path
ROOT=Path(__file__).parents[1]

def test_g4_report_keeps_all_comparators_development_only_and_gate_open():
    p=json.loads((ROOT/'diagnostics/G4_COMPARATOR_ELIGIBILITY_v753.json').read_text())
    assert p['gate_status']=='OPEN_NOT_PASSED'
    assert p['external_reviewer_obtained'] is False
    assert p['eligibility_decision'].startswith('ALL_METHODS_DEVELOPMENT_ONLY')
    assert all(not x['canonical_published_case_reproduced'] for x in p['methods'].values())
    assert p['confirmatory_experiments_run'] is False

def test_g4_report_source_hashes_and_protocol_digest_are_current():
    p=json.loads((ROOT/'diagnostics/G4_COMPARATOR_ELIGIBILITY_v753.json').read_text())
    for item in p['source_files']:
        assert hashlib.sha256((ROOT/item['path']).read_bytes()).hexdigest()==item['sha256']
    proto=json.loads((ROOT/p['protocol_path']).read_text())
    assert proto['protocol_sha256']==p['protocol_sha256']
    assert proto['execution_status']=='NO_BENCHMARK_EXECUTED_IN_V753'
