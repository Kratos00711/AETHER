import pytest
from aether_v6.bayes_rl_bbrl_evidence_ledger_v804 import build_ledger,verify_ledger

def base(): return dict(run_manifest={"status":"not_run"},protocol_request=None,semantic_records=[],paired_summary=None,provenance_class="fixture")
def test_fixture_ledger_roundtrip():
    x=build_ledger(**base()); assert verify_ledger(x)["valid"]
def test_native_requires_source_and_binary():
    x=base(); x["provenance_class"]="native_smoke"
    with pytest.raises(ValueError): build_ledger(**x)

def test_native_requires_execution_attestation():
    x=base(); x.update(provenance_class="native_smoke",source_commit="a"*40,native_binary_sha256="b"*64)
    with pytest.raises(ValueError): build_ledger(**x)

def test_native_attestation_binds_request_and_binary():
    req={"request_sha256":"c"*64}
    att={"status":"executed","returncode":0,"binary_sha256":"b"*64,"stdout_sha256":"d"*64,"request_sha256":"c"*64}
    x=base(); x.update(provenance_class="native_smoke",source_commit="a"*40,native_binary_sha256="b"*64,protocol_request=req,execution_attestation=att)
    ledger=build_ledger(**x); assert ledger["claims"]["native_execution_proven"]
def test_confirmatory_requires_pair_summary():
    x=base(); x.update(provenance_class="confirmatory",source_commit="a"*40,native_binary_sha256="b"*64,protocol_request={"request_sha256":"c"*64},execution_attestation={"status":"executed","returncode":0,"binary_sha256":"b"*64,"stdout_sha256":"d"*64,"request_sha256":"c"*64})
    with pytest.raises(ValueError): build_ledger(**x)
def test_tamper_detected():
    x=build_ledger(**base()); x["semantic_record_count"]=1
    with pytest.raises(ValueError): verify_ledger(x)
def test_bad_commit_rejected():
    x=base(); x.update(provenance_class="native_smoke",source_commit="bad",native_binary_sha256="b"*64)
    with pytest.raises(ValueError): build_ledger(**x)
def test_ledger_never_claims_parity():
    x=build_ledger(**base()); assert x["claims"]["algorithm_parity_proven"] is False
