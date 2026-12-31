from pathlib import Path
import json, tempfile
from aether_v6.paper_release_audit_v911 import audit

def test_v911_package_passes():
    root=Path(__file__).resolve().parents[3]
    package=root/"current/v6.2/publication/v9_11_final_paper_preparation"
    assert audit(root,package)==[]

def test_missing_figure_is_detected(tmp_path):
    root=Path(__file__).resolve().parents[3]
    package=root/"current/v6.2/publication/v9_11_final_paper_preparation"
    # Copy only package files, then remove one referenced figure.
    import shutil
    clone=tmp_path/"pkg"; shutil.copytree(package,clone)
    (clone/"figures/fig1_g1_multistep_effect.png").unlink()
    assert any("missing figure referenced" in e for e in audit(root,clone))

def test_claim_register_preserves_scope():
    root=Path(__file__).resolve().parents[3]
    p=root/"current/v6.2/publication/v9_11_final_paper_preparation/V9_11_CLAIM_TO_EVIDENCE_REGISTER.json"
    d=json.loads(p.read_text())
    assert "Track A hypothesis success" in d["excluded_or_prohibited_claims"]
    assert "real-world generalization" in d["excluded_or_prohibited_claims"]

def test_reference_metadata_audit_covers_four_recent_preprints():
    root=Path(__file__).resolve().parents[3]
    p=root/"current/v6.2/publication/v9_11_final_paper_preparation/V9_11_REFERENCE_METADATA_AUDIT.json"
    d=json.loads(p.read_text())
    assert [x["ref"] for x in d["items"]]==[13,14,15,16]
    assert d["items"][-1]["status"]=="author order corrected"
