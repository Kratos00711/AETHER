from __future__ import annotations

import hashlib
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_NAMES = {"SHA256SUMS.txt", "AETHER_SHA256SUMS.txt"}
GENERATED_VALIDATION = {
    "docs/phase1/PHASE1_VALIDATION.md",
    "docs/phase2/PHASE2_VALIDATION.md",
    "docs/phase2/PHASE2_RESULTS.json",
    "docs/phase3/PHASE3_VALIDATION.md",
    "docs/phase3/PHASE3_RESULTS.json",
    "docs/phase4/STATISTICAL_CALIBRATION_REPORT.md",
    "results/phase4/STATISTICAL_CALIBRATION_RESULTS.json",
    "results/phase4/RELIABILITY_BINS.csv",
    "results/phase4/PREDICTIVE_METRICS.csv",
    "results/phase3_arena/P3_ARENA_VALIDATION.json",
    "results/phase4_think/P4_THINK_DEV_RESULTS.json",
    "results/phase5/P5_ALLOCATOR_DEV_RESULTS.json",
}


def _project_files() -> set[str]:
    files: set[str] = set()
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        relative = path.relative_to(ROOT)
        rel = relative.as_posix()
        if any(part in {"__pycache__", ".pytest_cache", ".git"} for part in relative.parts):
            continue
        if path.suffix == ".pyc" or path.name in MANIFEST_NAMES or rel in GENERATED_VALIDATION:
            continue
        files.add(rel)
    return files


def test_checksum_manifest_entries_match_current_files_and_cover_project():
    manifest = ROOT / "SHA256SUMS.txt"
    assert manifest.is_file()
    listed: set[str] = set()
    for line in manifest.read_text(encoding="utf-8").splitlines():
        digest, rel = line.split("  ", 1)
        rel = rel.removeprefix("./")
        assert rel not in listed, rel
        listed.add(rel)
        assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == digest, rel
    assert listed == _project_files(), {
        "unlisted": sorted(_project_files() - listed),
        "missing": sorted(listed - _project_files()),
    }


def test_original_phase0_zip_is_preserved_and_checksummed():
    archive = ROOT / "archive/phase0/TRIAGE_Phase0_Final.zip"
    expected = (ROOT / "archive/phase0/ARCHIVE_SHA256.txt").read_text().split()[0]
    assert hashlib.sha256(archive.read_bytes()).hexdigest() == expected


def test_original_phase0_extracted_snapshot_manifest_matches_archive_contents():
    archive = ROOT / "archive/phase0/TRIAGE_Phase0_Final.zip"
    manifest = ROOT / "archive/phase0/SHA256SUMS_original_extracted_snapshot.txt"
    with zipfile.ZipFile(archive) as zf:
        names = set(zf.namelist())
        for line in manifest.read_text(encoding="utf-8").splitlines():
            digest, rel = line.split("  ", 1)
            candidates = [name for name in names if name.endswith("/" + rel)]
            assert len(candidates) == 1, rel
            assert hashlib.sha256(zf.read(candidates[0])).hexdigest() == digest, rel
