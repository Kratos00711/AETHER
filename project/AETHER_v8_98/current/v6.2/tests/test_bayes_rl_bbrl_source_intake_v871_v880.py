import json, zipfile
from pathlib import Path
import pytest
from aether_v6.bayes_rl_bbrl_source_intake_v871 import (
    build_tree_manifest, extract_source_zip, verify_license, verify_pdf,
    build_intake_record, SUPPLEMENTS,
)

def make_zip(path, members):
    with zipfile.ZipFile(path,"w",zipfile.ZIP_DEFLATED) as z:
        for name,data in members.items(): z.writestr(name,data)

def test_safe_source_zip_extraction_and_tree_manifest(tmp_path):
    z=tmp_path/"src.zip"; make_zip(z,{"BBRL-abc/LICENSE.md":b"GNU GENERAL PUBLIC LICENSE Version 2, June 1991", "BBRL-abc/src/a.cpp":b"int main(){}"})
    out=tmp_path/"tree"; info=extract_source_zip(z,out)
    assert info["file_count"]==2
    manifest=build_tree_manifest(out)
    assert manifest["file_count"]==2 and len(manifest["tree_sha256"])==64
    assert verify_license(out)["valid"]

def test_zip_path_traversal_rejected(tmp_path):
    z=tmp_path/"bad.zip"; make_zip(z,{"root/../../escape.txt":b"bad"})
    with pytest.raises(ValueError,match="unsafe ZIP member"):
        extract_source_zip(z,tmp_path/"out")

def test_zip_requires_single_root(tmp_path):
    z=tmp_path/"bad.zip"; make_zip(z,{"one/a":b"1","two/b":b"2"})
    with pytest.raises(ValueError,match="top-level"):
        extract_source_zip(z,tmp_path/"out")

def test_pdf_signature_and_role_binding(tmp_path):
    p=tmp_path/"s2.pdf"; p.write_bytes(b"%PDF-1.4\n"+b"x"*200)
    row=verify_pdf(p,"S2")
    assert row["valid"] and row["doi"]==SUPPLEMENTS["S2"]["doi"]
    assert verify_pdf(p,"S3")["doi"]==SUPPLEMENTS["S3"]["doi"]

def test_pdf_html_or_short_payload_rejected(tmp_path):
    p=tmp_path/"bad.pdf"; p.write_bytes(b"<html>not a pdf</html>")
    assert not verify_pdf(p,"S2")["valid"]

def test_intake_record_marks_release_as_candidate_not_historical_proof(tmp_path):
    source=tmp_path/"source"; source.mkdir()
    (source/"LICENSE.md").write_text("GNU GENERAL PUBLIC LICENSE Version 2, June 1991")
    (source/"x.cpp").write_text("int main(){}")
    archive=tmp_path/"source.zip"; make_zip(archive,{"BBRL/LICENSE.md":(source/"LICENSE.md").read_bytes(),"BBRL/x.cpp":(source/"x.cpp").read_bytes()})
    s2=tmp_path/"S2.pdf"; s3=tmp_path/"S3.pdf"
    s2.write_bytes(b"%PDF-1.4\n"+b"2"*200); s3.write_bytes(b"%PDF-1.4\n"+b"3"*200)
    row=build_intake_record(release_tag="2.0",commit_sha="a"*40,archive_path=archive,source_root=source,
        s2_path=s2,s3_path=s3,release_api_url="https://api.github.com/release",commit_api_url="https://api.github.com/commit",
        archive_url="https://api.github.com/archive",supplement_urls={"S2":"https://plos/s2","S3":"https://plos/s3"},
        retrieved_at_utc="2026-12-05T00:00:00Z")
    assert row["valid_artifact_intake"]
    assert row["interpretation"]["release_tag_is_candidate_not_paper_revision_proof"] is True
    assert row["interpretation"]["native_parity_established"] is False

def test_intake_rejects_short_commit(tmp_path):
    source=tmp_path/"source"; source.mkdir(); (source/"LICENSE.md").write_text("GNU GENERAL PUBLIC LICENSE Version 2")
    archive=tmp_path/"a.zip"; make_zip(archive,{"r/LICENSE.md":b"GNU GENERAL PUBLIC LICENSE Version 2"})
    p=tmp_path/"s.pdf"; p.write_bytes(b"%PDF-1.4\n"+b"x"*200)
    row=build_intake_record(release_tag="2.0",commit_sha="abc",archive_path=archive,source_root=source,s2_path=p,s3_path=p,
        release_api_url="x",commit_api_url="x",archive_url="x",supplement_urls={"S2":"x","S3":"x"},retrieved_at_utc="now")
    assert not row["valid_artifact_intake"]
    assert any("commit SHA" in e for e in row["errors"])

def test_intake_rejects_tree_that_does_not_match_archive(tmp_path):
    source=tmp_path/"source"; source.mkdir()
    (source/"LICENSE.md").write_text("GNU GENERAL PUBLIC LICENSE Version 2, June 1991")
    (source/"unexpected.cpp").write_text("not in archive")
    archive=tmp_path/"source.zip"
    make_zip(archive,{"BBRL/LICENSE.md":b"GNU GENERAL PUBLIC LICENSE Version 2, June 1991","BBRL/actual.cpp":b"int main(){}"})
    s2=tmp_path/"S2.pdf"; s3=tmp_path/"S3.pdf"
    s2.write_bytes(b"%PDF-1.4\n"+b"2"*200); s3.write_bytes(b"%PDF-1.4\n"+b"3"*200)
    row=build_intake_record(release_tag="2.0",commit_sha="a"*40,archive_path=archive,source_root=source,
        s2_path=s2,s3_path=s3,release_api_url="x",commit_api_url="x",archive_url="x",
        supplement_urls={"S2":"x","S3":"x"},retrieved_at_utc="now")
    assert not row["valid_artifact_intake"]
    assert any("does not match" in e for e in row["errors"])
