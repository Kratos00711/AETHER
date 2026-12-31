import json
from pathlib import Path
import pytest
from aether_v6.bayes_rl_bbrl_native_admission_v791 import evaluate_admission, tree_digest

SHA="a"*40; ARCHIVE="b"*64

def write(p,obj):
    p.write_text(json.dumps(obj),encoding="utf-8"); return p

def fixtures(tmp):
    src=tmp/"BBRL"; src.mkdir(); (src/"CMakeLists.txt").write_text("cmake_minimum_required(VERSION 3.15)\n")
    snap=tree_digest(src)
    audit=write(tmp/"audit.json",{"actual_upstream_source_available":True,"audit_executed_on_upstream_source":True})
    recon=write(tmp/"recon.json",{"acquisition_succeeded":True,"source_archive_obtained":True,"commit_sha_obtained":True,"commit_sha":SHA,"source_tree_sha256":snap["sha256"]})
    pre=write(tmp/"pre.json",{"minimum_preflight":{"ready_for_cmake_configure_attempt":True},"source_snapshot":snap})
    review={"license_reviewed":True,"cmake_commands_reviewed":True,"dependencies_reviewed":True,"targets_reviewed":True}
    return src,audit,recon,pre,review

def test_admission_requires_consistent_pinned_evidence(tmp_path):
    src,a,r,p,review=fixtures(tmp_path)
    out=evaluate_admission(src,a,r,p,SHA,ARCHIVE,review)
    assert out["admitted_for_manual_configure_review"] is True
    assert out["command_plan"]["commands_executed"] is False
    assert out["native_buildability_established"] is False

def test_current_v788_v789_v790_evidence_fails_closed(tmp_path):
    src=tmp_path/"src"; src.mkdir(); (src/"x.cpp").write_text("int x;\n")
    audit=write(tmp_path/"a.json",{"actual_upstream_source_available":False,"audit_executed_on_upstream_source":False})
    recon=write(tmp_path/"r.json",{"acquisition_succeeded":False,"source_archive_obtained":False,"commit_sha_obtained":False})
    pre=write(tmp_path/"p.json",{"minimum_preflight":{"ready_for_cmake_configure_attempt":True},"source_snapshot":None})
    out=evaluate_admission(src,audit,recon,pre,"a"*40,"b"*64,{})
    assert out["admitted_for_manual_configure_review"] is False
    assert len(out["blockers"]) >= 8
    assert out["native_configure_executed"] is False

def test_fingerprint_mismatch_blocks(tmp_path):
    src,a,r,p,review=fixtures(tmp_path)
    (src/"new.cpp").write_text("int y;\n")
    out=evaluate_admission(src,a,r,p,SHA,ARCHIVE,review)
    assert any("fingerprint differs" in x for x in out["blockers"])

def test_symlink_is_rejected(tmp_path):
    src=tmp_path/"src"; src.mkdir(); target=tmp_path/"target"; target.write_text("x")
    (src/"link").symlink_to(target)
    with pytest.raises(ValueError): tree_digest(src)

def test_missing_review_attestation_blocks(tmp_path):
    src,a,r,p,review=fixtures(tmp_path); review["targets_reviewed"]=False
    out=evaluate_admission(src,a,r,p,SHA,ARCHIVE,review)
    assert any("targets_reviewed" in x for x in out["blockers"])
