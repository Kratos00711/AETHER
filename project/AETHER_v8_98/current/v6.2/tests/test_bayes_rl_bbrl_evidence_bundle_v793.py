import json
from aether_v6.bayes_rl_bbrl_evidence_bundle_v793 import validate_evidence_bundle

def put(p,obj): p.write_text(json.dumps(obj)); return p
def bundle(tmp):
    sha="a"*40; fp="c"*64
    objs={"acquisition":{"resolved_commit_sha":sha,"archive_sha256":"b"*64},
    "ingestion":{"commit_sha":sha}, "audit":{"audit_executed_on_upstream_source":True},
    "recon":{"acquisition_succeeded":True,"commit_sha":sha,"source_snapshot":{"sha256":fp}},
    "preflight":{"source_snapshot":{"sha256":fp}},
    "admission":{"admitted_for_manual_configure_review":True,"commit_sha":sha,"source_identity":{"tree_snapshot":{"sha256":fp}}}}
    return {k:put(tmp/(k+".json"),v) for k,v in objs.items()}
def test_consistent_bundle_validates(tmp_path):
    r=validate_evidence_bundle(bundle(tmp_path)); assert r["valid"] and not r["blockers"]
def test_fingerprint_mismatch_blocks(tmp_path):
    p=bundle(tmp_path); obj=json.loads(p["preflight"].read_text()); obj["source_snapshot"]["sha256"]="d"*64; p["preflight"].write_text(json.dumps(obj))
    r=validate_evidence_bundle(p); assert not r["valid"] and any("fingerprints disagree" in x for x in r["blockers"])
def test_unpinned_acquisition_blocks(tmp_path):
    p=bundle(tmp_path); obj=json.loads(p["acquisition"].read_text()); obj["resolved_commit_sha"]="master"; p["acquisition"].write_text(json.dumps(obj))
    r=validate_evidence_bundle(p); assert not r["valid"] and any("full lowercase commit SHA" in x for x in r["blockers"])
def test_missing_report_blocks(tmp_path):
    p=bundle(tmp_path); p.pop("audit"); r=validate_evidence_bundle(p); assert not r["valid"]
