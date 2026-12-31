import json
from pathlib import Path
import importlib.util

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / 'publication' / 'v9_35_seed_inventory'

def test_inventory_is_explicitly_blocked_and_does_not_claim_disjointness():
    gate = json.loads((ART / 'V9_35_GATE.json').read_text())
    inventory = json.loads((ART / 'V9_35_SEED_RNG_INVENTORY.json').read_text())
    assert gate['status'] == 'BLOCKED'
    assert gate['disjointness_certified'] is False
    assert gate['confirmatory_seed_generation_performed'] is False
    assert gate['experiments_executed'] is False
    assert inventory['confirmatory_seed_generation_performed'] is False
    assert inventory['experiments_executed'] is False
    assert inventory['candidate_files_with_seed_or_rng_mentions'] > 0
    assert inventory['nested_archives']
    assert inventory['excluded_or_unparsed']

def test_active_branch_ledger_is_in_candidate_inventory():
    inventory = json.loads((ART / 'V9_35_SEED_RNG_INVENTORY.json').read_text())
    matches = [x for x in inventory['candidate_file_hashes'] if x['source'].endswith('current/v6.2/results/dev/uct_v6_44_seed_ledger.json')]
    assert matches
    assert matches[0]['sha256'] == 'f20a19b2ec5a412650b86808357e68cfe1125c5718e179c9239ab6a9a944d299'

def test_candidate_classifier_normalizes_windows_path_separators():
    script = ROOT / 'tools' / 'build_seed_inventory_v935.py'
    spec = importlib.util.spec_from_file_location('build_seed_inventory_v935', script)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert module.classify(r'C:\\archive\\historical\\TrackB\\seed_manifest.json') == 'historical_unresolved'
    assert module.classify(r'C:\\runs\\dev\\results\\seed_ledger.json') == 'development'
