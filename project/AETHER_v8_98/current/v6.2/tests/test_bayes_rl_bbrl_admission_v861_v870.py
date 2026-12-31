import hashlib, json, sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from aether_v6.bayes_rl_bbrl_admission_v861 import (
    build_source_tree_manifest, verify_source_archive_record,
    verify_supplement_records, validate_panel_split, validate_run_records,
    validate_configuration_freeze, validate_resource_records,
    build_execution_admission, canonical_sha256,
)

def sha(data): return hashlib.sha256(data).hexdigest()

def test_source_tree_manifest_hashes_all_regular_files(tmp_path):
    (tmp_path/"src").mkdir(); (tmp_path/"src"/"a.cpp").write_bytes(b"int main(){}")
    m=build_source_tree_manifest(tmp_path)
    assert m["files"][0]["path"]=="src/a.cpp"
    assert m["files"][0]["sha256"]==sha(b"int main(){}")
    assert len(m["tree_sha256"])==64

def test_source_tree_rejects_symlinks(tmp_path):
    f=tmp_path/"real"; f.write_text("x")
    (tmp_path/"link").symlink_to(f)
    with pytest.raises(ValueError, match="symlink"):
        build_source_tree_manifest(tmp_path)

def test_source_record_requires_full_immutable_commit():
    r={"repository":"https://github.com/mcastron/BBRL","commit_sha":"abc",
       "archive_sha256":"a"*64,"archive_ref":"abc","license":"GPL-2.0",
       "license_file_sha256":"b"*64,"branch_only":False}
    out=verify_source_archive_record(r)
    assert not out["valid"] and any("40-character" in x for x in out["errors"])

def test_source_record_rejects_mutable_branch_snapshot():
    r={"repository":"https://github.com/mcastron/BBRL","commit_sha":"a"*40,
       "archive_sha256":"a"*64,"archive_ref":"a"*40,"license":"GPL-2.0",
       "license_file_sha256":"b"*64,"branch_only":True}
    assert not verify_source_archive_record(r)["valid"]

def test_source_archive_bytes_are_hash_checked(tmp_path):
    archive=tmp_path/"source.zip"; archive.write_bytes(b"archive")
    r={"repository":"https://github.com/mcastron/BBRL","commit_sha":"a"*40,
       "archive_sha256":sha(b"archive"),"archive_ref":"a"*40,"license":"GPL-2.0",
       "license_file_sha256":"b"*64,"branch_only":False}
    assert verify_source_archive_record(r,archive_path=archive)["valid"]
    archive.write_bytes(b"tampered")
    assert not verify_source_archive_record(r,archive_path=archive)["valid"]

def test_source_tree_and_license_hash_checked(tmp_path):
    (tmp_path/"LICENSE").write_bytes(b"GPL")
    (tmp_path/"x.cpp").write_bytes(b"int x;")
    tree=build_source_tree_manifest(tmp_path)
    r={"repository":"https://github.com/mcastron/BBRL","commit_sha":"a"*40,
       "archive_sha256":"b"*64,"archive_ref":"a"*40,"license":"GPL-2.0",
       "license_file_sha256":sha(b"GPL"),"tree_sha256":tree["tree_sha256"],"branch_only":False}
    out=verify_source_archive_record(r,source_root=tmp_path)
    assert out["valid"] and out["source_identity_verified"]

def test_supplement_records_require_exact_s2_s3(tmp_path):
    rows=[]
    for role,doi in [("S2","10.1371/journal.pone.0157088.s002"),("S3","10.1371/journal.pone.0157088.s003")]:
        name=role+".pdf"; payload=b"%PDF-1.4\\n"+role.encode()+b"\\n%%EOF"
        (tmp_path/name).write_bytes(payload)
        rows.append({"role":role,"doi":doi,"path":name,"sha256":sha(payload),"media_type":"application/pdf"})
    out=verify_supplement_records(rows,base_dir=tmp_path)
    assert out["all_supplements_verified"]

def test_supplement_records_fail_when_bytes_missing(tmp_path):
    rows=[{"role":"S2","doi":"10.1371/journal.pone.0157088.s002","path":"S2.pdf","sha256":"a"*64,"media_type":"application/pdf"}]
    out=verify_supplement_records(rows,base_dir=tmp_path)
    assert not out["valid"] and any("S3" in e for e in out["errors"])

def test_supplement_path_traversal_rejected(tmp_path):
    outside=tmp_path.parent/"outside.pdf"; outside.write_bytes(b"x")
    rows=[]
    for role,doi in [("S2","10.1371/journal.pone.0157088.s002"),("S3","10.1371/journal.pone.0157088.s003")]:
        rows.append({"role":role,"doi":doi,"path":"../outside.pdf","sha256":sha(b"x"),"media_type":"application/pdf"})
    assert not verify_supplement_records(rows,base_dir=tmp_path)["valid"]

def panel():
    return {"tuning_mdp_ids":["t1","t2"],"confirmatory_mdp_ids":["c1","c2"]}

def test_panel_split_disjoint_and_digest():
    out=validate_panel_split(panel())
    assert out["valid"] and out["overlap_count"]==0
    p=panel(); p["panel_split_sha256"]=out["panel_split_sha256"]
    assert validate_panel_split(p)["valid"]

def test_panel_split_rejects_overlap_and_duplicates():
    p=panel(); p["confirmatory_mdp_ids"]=["c1","t1"]
    p["tuning_mdp_ids"]=["t1","t1"]
    out=validate_panel_split(p)
    assert not out["valid"] and len(out["errors"])>=2

def run_rows(mode="historical_bbrl"):
    rows=[]
    for method in ["BAMCP","BEB-BBRL","SBOSS","BFS3/FSSS"]:
        for mdp in ["m1","m2"]:
            rows.append({"method":method,"mdp_id":mdp,"trajectory_id":"0","return":1.0})
    return rows

def test_historical_run_panel_valid():
    assert validate_run_records(run_rows(),mode="historical_bbrl")["valid"]

def test_historical_run_rejects_duplicate_trajectory_per_mdp():
    rows=run_rows(); rows.append({"method":"BAMCP","mdp_id":"m1","trajectory_id":"1","return":2.0})
    assert not validate_run_records(rows,mode="historical_bbrl")["valid"]

def test_prospective_run_allows_distinct_nested_trajectories():
    rows=run_rows("aether_budget_matched")
    rows.extend([{"method":"BAMCP","mdp_id":"m1","trajectory_id":"1","return":2.0}])
    assert validate_run_records(rows,mode="aether_budget_matched")["valid"]
    rows.append({"method":"BAMCP","mdp_id":"m1","trajectory_id":"1","return":3.0})
    assert not validate_run_records(rows,mode="aether_budget_matched")["valid"]

def test_run_panel_mismatch_rejected():
    rows=run_rows(); rows=[r for r in rows if not (r["method"]=="SBOSS" and r["mdp_id"]=="m2")]
    assert not validate_run_records(rows,mode="historical_bbrl")["valid"]

def test_configuration_freeze_binds_disjoint_panels():
    p=panel(); split=validate_panel_split(p)
    c={"configuration_sha256":"a"*64,"selection_panel":"tuning",
       "confirmatory_outcomes_accessed":False,"frozen":True,
       "freeze_timestamp_utc":"2026-12-05T12:00:00Z","panel_split_sha256":split["panel_split_sha256"]}
    assert validate_configuration_freeze(c,p)["valid"]

def test_configuration_freeze_rejects_confirmatory_peeking():
    p=panel(); split=validate_panel_split(p)
    c={"configuration_sha256":"a"*64,"selection_panel":"confirmatory",
       "confirmatory_outcomes_accessed":True,"frozen":True,
       "freeze_timestamp_utc":"2026-12-05T12:00:00Z","panel_split_sha256":split["panel_split_sha256"]}
    assert not validate_configuration_freeze(c,p)["valid"]

def test_historical_resource_records_reject_enforced_budget_claim():
    r=[{"offline_seconds":1.,"online_seconds":2.,"peak_rss_bytes":100,"agent_side_budget_enforced":True}]
    assert not validate_resource_records(r,mode="historical_bbrl")["valid"]

def test_matched_resources_require_equal_budget():
    rows=[{"offline_seconds":1.,"online_seconds":2.,"peak_rss_bytes":100,"agent_side_budget_enforced":True,"budget_units":10},
          {"offline_seconds":1.,"online_seconds":2.,"peak_rss_bytes":100,"agent_side_budget_enforced":True,"budget_units":20}]
    assert not validate_resource_records(rows,mode="aether_budget_matched")["valid"]

def test_matched_resources_accept_common_budget():
    rows=[{"offline_seconds":1.,"online_seconds":2.,"peak_rss_bytes":100,"agent_side_budget_enforced":True,"budget_units":10} for _ in range(4)]
    assert validate_resource_records(rows,mode="aether_budget_matched")["valid"]

def test_execution_admission_never_authorizes_automatically():
    good={"valid":True,"commit_sha":"a"*40,"source_identity_verified":True}
    supp={"valid":True,"all_supplements_verified":True}
    result=build_execution_admission(source_audit=good,supplement_audit=supp,panel_audit=good,
        run_audit=good,config_audit=good,resource_audit=good,
        native_build={"build_verified":True,"binary_sha256":"b"*64,"source_commit":"a"*40})
    assert result["admission"]=="READY_FOR_MANUAL_REVIEW"
    assert result["execution_authorized"] is False
    assert result["claims"]["native_parity"] is False

def test_execution_admission_blocks_without_native_build():
    good={"valid":True,"source_identity_verified":False}
    supp={"valid":True,"all_supplements_verified":False}
    result=build_execution_admission(source_audit=good,supplement_audit=supp,panel_audit=good,
        run_audit=good,config_audit=good,resource_audit=good,native_build=None)
    assert result["admission"]=="BLOCKED" and "native_build" in result["failed_components"]


def test_supplement_rejects_non_pdf_bytes_even_with_pdf_suffix(tmp_path):
    rows=[]
    for role,doi in [("S2","10.1371/journal.pone.0157088.s002"),("S3","10.1371/journal.pone.0157088.s003")]:
        payload=b"not really a pdf"
        (tmp_path/(role+".pdf")).write_bytes(payload)
        rows.append({"role":role,"doi":doi,"path":role+".pdf","sha256":sha(payload),"media_type":"application/pdf"})
    assert not verify_supplement_records(rows,base_dir=tmp_path)["valid"]

def test_execution_admission_requires_actual_source_and_supplement_bytes():
    src={"valid":True,"source_identity_verified":False,"commit_sha":"a"*40}
    supp={"valid":True,"all_supplements_verified":False}
    good={"valid":True}
    out=build_execution_admission(source_audit=src,supplement_audit=supp,panel_audit=good,
        run_audit=good,config_audit=good,resource_audit=good,
        native_build={"build_verified":True,"binary_sha256":"b"*64,"source_commit":"a"*40})
    assert out["admission"]=="BLOCKED"
    assert "source_identity_verified" in out["failed_components"]
    assert "supplement_bytes_verified" in out["failed_components"]


def test_panel_split_handles_malformed_unhashable_ids_fail_closed():
    p={"tuning_mdp_ids":[{"bad":"id"}],"confirmatory_mdp_ids":["c1"]}
    out=validate_panel_split(p)
    assert not out["valid"]

def test_configuration_freeze_rejects_malformed_iso_timestamp():
    p=panel(); split=validate_panel_split(p)
    c={"configuration_sha256":"a"*64,"selection_panel":"tuning",
       "confirmatory_outcomes_accessed":False,"frozen":True,
       "freeze_timestamp_utc":"yesterdayZ","panel_split_sha256":split["panel_split_sha256"]}
    assert not validate_configuration_freeze(c,p)["valid"]
