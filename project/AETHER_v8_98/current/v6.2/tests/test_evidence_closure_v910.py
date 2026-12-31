import pytest
from aether_v6.evidence_closure_v910 import validate_ledger

BASE = {"schema": "aether.evidence_closure.v910", "entries": [{
    "id": "E1", "topic": "test", "status": "CLOSED", "finding": "verified",
    "basis": "source", "claim_boundary": "limited", "next_action": "none"}]}


def test_valid_closed_ledger():
    assert validate_ledger(BASE)["overall_status"] == "CLOSED"


def test_open_ledger_remains_open():
    x = {**BASE, "entries": [{**BASE["entries"][0], "status": "OPEN", "next_action": "resolve"}]}
    assert validate_ledger(x)["overall_status"] == "OPEN"


def test_duplicate_ids_rejected():
    x = {**BASE, "entries": BASE["entries"] * 2}
    with pytest.raises(ValueError): validate_ledger(x)


def test_unknown_status_rejected():
    x = {**BASE, "entries": [{**BASE["entries"][0], "status": "DONE"}]}
    with pytest.raises(ValueError): validate_ledger(x)


def test_closed_entry_requires_no_next_action():
    x = {**BASE, "entries": [{**BASE["entries"][0], "next_action": "investigate"}]}
    with pytest.raises(ValueError): validate_ledger(x)


def test_open_entry_requires_next_action():
    x = {**BASE, "entries": [{**BASE["entries"][0], "status": "OPEN"}]}
    with pytest.raises(ValueError): validate_ledger(x)


def test_missing_claim_boundary_rejected():
    e = dict(BASE["entries"][0]); del e["claim_boundary"]
    with pytest.raises(ValueError): validate_ledger({**BASE, "entries": [e]})


def test_empty_ledger_rejected():
    with pytest.raises(ValueError): validate_ledger({**BASE, "entries": []})
