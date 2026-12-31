import json
from pathlib import Path


def test_v936_gate_keeps_stage3_blocked():
    root = Path(__file__).resolve().parents[1]
    gate = json.loads((root / 'publication/v9_36_nested_archive_rng_reconciliation/V9_36_GATE.json').read_text())
    assert gate['global_seed_stream_disjointness_certified'] is False
    assert gate['confirmatory_seed_generation_authorized'] is False
    assert gate['experiments_run'] is False
    assert gate['stage3_admitted'] is False


def test_v936_archive_duplicates_are_hash_based_and_inventory_nonempty():
    root = Path(__file__).resolve().parents[1]
    inv = json.loads((root / 'publication/v9_36_nested_archive_rng_reconciliation/V9_36_NESTED_ARCHIVE_RNG_RECONCILIATION.json').read_text())
    assert inv['archive_path_count'] == 13
    assert inv['unique_archive_sha256_count'] == 10
    assert inv['nested_archive_members_expanded_recursively'] > 0
    assert inv['active_src_rng_seed_callsites']
    assert inv['manifest_summaries']


def test_v936_does_not_overclaim_disjointness():
    root = Path(__file__).resolve().parents[1]
    inv = json.loads((root / 'publication/v9_36_nested_archive_rng_reconciliation/V9_36_NESTED_ARCHIVE_RNG_RECONCILIATION.json').read_text())
    assert any('does not prove' in x.lower() or 'do not prove' in x.lower() for x in inv['limitations'])
