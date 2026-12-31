from __future__ import annotations
import json, sys, zipfile
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from aether_v6.bayes_rl_bbrl_local_conformance_v881 import audit_local_bundle


def make_source_zip(path: Path, *, include_agents=True):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("BBRL-test/CMakeLists.txt", "cmake_minimum_required(VERSION 3.10)\nproject(BBRL)\nadd_executable(bbrl main.cpp)\n")
        z.writestr("BBRL-test/LICENSE", "GNU GENERAL PUBLIC LICENSE\nVersion 2, June 1991\n")
        if include_agents:
            z.writestr("BBRL-test/agents.h", "class BFS3Agent {};\nclass SBOSSAgent {};\nclass BEBAgent {};\n")
            z.writestr("BBRL-test/options.cpp", 'const char* a="--delta"; const char* b="--C";\n')
        else:
            z.writestr("BBRL-test/main.cpp", "int main(){return 0;}\n")


def test_local_bundle_audit_is_lexical_and_never_promotes(tmp_path):
    archive = tmp_path / "source.zip"
    make_source_zip(archive)
    report = audit_local_bundle(source_archive=archive, output_dir=tmp_path / "out",
                                intake_record_path=None)
    assert report["source_contract"]["missing_agent_class_names"] == []
    assert report["build_recon_summary"]["cmake_lists_count"] == 1
    assert report["license_audit"]["valid"] is True
    assert report["provenance"]["verified"] is False
    assert report["native_conformance_plan"]["status"] == "blocked"
    assert report["claims"]["native_build_performed"] is False
    assert report["claims"]["algorithm_parity_established"] is False
    assert (tmp_path / "out" / "BBRL_LOCAL_SOURCE_CONFORMANCE_v881.json").is_file()


def test_commit_string_without_intake_record_is_not_provenance(tmp_path):
    archive = tmp_path / "source.zip"
    make_source_zip(archive)
    # There is intentionally no CLI/API for a bare commit claim: it cannot verify provenance.
    report = audit_local_bundle(source_archive=archive, output_dir=tmp_path / "out")
    assert report["provenance"]["verified"] is False
    assert any("no acquisition intake record" in x for x in report["provenance"]["errors"])


def test_missing_class_names_are_reported_not_inferred(tmp_path):
    archive = tmp_path / "source.zip"
    make_source_zip(archive, include_agents=False)
    report = audit_local_bundle(source_archive=archive, output_dir=tmp_path / "out")
    assert report["source_contract"]["found_agent_class_names"] == []
    assert set(report["source_contract"]["missing_agent_class_names"]) == {"BFS3Agent", "SBOSSAgent", "BEBAgent"}
    assert report["native_conformance_plan"]["status"] == "blocked"


def test_intake_record_must_bind_exact_archive_and_tree(tmp_path):
    archive = tmp_path / "source.zip"
    make_source_zip(archive)
    fake = {
        "valid_artifact_intake": True,
        "commit_sha": "a" * 40,
        "archive_sha256": "0" * 64,
        "tree_manifest": {"tree_sha256": "1" * 64},
        "retrieval": {"release_api_url": "x", "commit_api_url": "x", "archive_url": "x", "retrieved_at_utc": "x"},
    }
    intake = tmp_path / "intake.json"
    intake.write_text(json.dumps(fake))
    report = audit_local_bundle(source_archive=archive, output_dir=tmp_path / "out",
                                intake_record_path=intake)
    assert report["provenance"]["verified"] is False
    assert any("archive SHA-256" in x for x in report["provenance"]["errors"])
    assert any("tree digest" in x for x in report["provenance"]["errors"])


def test_supplement_roles_are_bound_separately(tmp_path):
    archive = tmp_path / "source.zip"
    make_source_zip(archive)
    s2 = tmp_path / "s2.pdf"
    s3 = tmp_path / "s3.pdf"
    s2.write_bytes(b"%PDF-1.4\n" + b"x" * 200)
    s3.write_bytes(b"not a pdf" + b"x" * 200)
    report = audit_local_bundle(source_archive=archive, output_dir=tmp_path / "out",
                                s2_pdf=s2, s3_pdf=s3)
    assert report["supplements"]["S2"]["valid"] is True
    assert report["supplements"]["S3"]["valid"] is False
    assert report["claims"]["historical_paper_revision_established"] is False


def test_output_report_is_strict_json(tmp_path):
    archive = tmp_path / "source.zip"
    make_source_zip(archive)
    out = tmp_path / "out"
    audit_local_bundle(source_archive=archive, output_dir=out)
    parsed = json.loads((out / "BBRL_LOCAL_SOURCE_CONFORMANCE_v881.json").read_text())
    assert parsed["schema"] == "aether.bbrl.local_source_conformance.v881"
