import json
import pytest
from aether_v4.seed_ledger import SeedLedger, seed_fingerprint


def make_ledger(tmp_path):
    path = tmp_path / 'ledger.json'
    entries = {
        'p1': {'gate':'G1','role':'primary','seed_sha256':seed_fingerprint(111),'status':'unused'},
        'r1': {'gate':'G1','role':'reserve','seed_sha256':seed_fingerprint(222),'status':'unused'},
    }
    path.write_text(json.dumps({'entries':entries,'consumed_count':0,'retired_count':0}))
    return path


def test_seed_ledger_consumes_exactly_once(tmp_path):
    path=make_ledger(tmp_path); ledger=SeedLedger(path)
    out=ledger.consume('p1',111,'test-run-1')
    assert out['status']=='consumed'
    with pytest.raises(RuntimeError): ledger.consume('p1',111,'test-run-2')
    assert ledger.read()['consumed_count']==1


def test_seed_ledger_rejects_unknown_or_wrong_seed(tmp_path):
    ledger=SeedLedger(make_ledger(tmp_path))
    with pytest.raises(KeyError): ledger.consume('not-registered',111,'x')
    with pytest.raises(ValueError): ledger.consume('p1',999,'x')
    ledger.assert_all_unused()


def test_reserve_requires_retired_primary(tmp_path):
    ledger=SeedLedger(make_ledger(tmp_path))
    with pytest.raises(RuntimeError): ledger.consume('r1',222,'reserve-run')
    ledger.retire('p1','partial chunk outcome was inspected',outcome_inspected=True)
    ledger.consume('r1',222,'reserve-run')
    assert ledger.read()['entries']['r1']['status']=='consumed'


def test_uninspected_primary_must_be_resumed(tmp_path):
    ledger=SeedLedger(make_ledger(tmp_path))
    with pytest.raises(ValueError): ledger.retire('p1','chunk interrupted',outcome_inspected=False)
    ledger.assert_all_unused()
