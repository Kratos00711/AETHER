import json
import zipfile
from pathlib import Path

import pytest

from aether_v6.bayes_rl_bbrl_source_ingest_v786 import (
    SourceArchiveError, ingest_bbrl_archive,
)

SHA = "0123456789abcdef0123456789abcdef01234567"


def make_zip(path: Path, files: dict[str, str]):
    with zipfile.ZipFile(path, "w") as z:
        for name, content in files.items():
            z.writestr(name, content)


def test_ingest_records_commit_archive_hash_and_algorithm_symbols(tmp_path):
    archive = tmp_path / "bbrl.zip"
    make_zip(archive, {
        "BBRL/src/BFS3Agent.cpp": "class BFS3Agent {};",
        "BBRL/src/SBOSSAgent.h": "class SBOSSAgent {};",
        "BBRL/src/BEBAgent.cpp": "class BEBAgent {};",
        "BBRL/README.md": "upstream readme",
    })
    out = tmp_path / "source"
    result = ingest_bbrl_archive(archive, out, commit_sha=SHA)
    assert result["commit_sha"] == SHA
    assert result["all_three_agent_symbols_found"] is True
    assert result["cpp_source_count"] == 3
    manifest = json.loads((out / "AETHER_BBRL_SOURCE_INGEST_MANIFEST_v786.json").read_text())
    assert manifest["native_semantic_parity_established"] is False


def test_commit_sha_is_mandatory_and_immutable(tmp_path):
    archive = tmp_path / "bbrl.zip"
    make_zip(archive, {"src/a.cpp": "int main() {}"})
    with pytest.raises(SourceArchiveError):
        ingest_bbrl_archive(archive, tmp_path / "out", commit_sha="master")


@pytest.mark.parametrize("bad", ["../escape.cpp", "/absolute.cpp", "C:\\escape.cpp"])
def test_unsafe_zip_paths_rejected(tmp_path, bad):
    archive = tmp_path / "bad.zip"
    make_zip(archive, {bad: "bad"})
    with pytest.raises(SourceArchiveError):
        ingest_bbrl_archive(archive, tmp_path / "out", commit_sha=SHA)


def test_nonempty_destination_rejected(tmp_path):
    archive = tmp_path / "bbrl.zip"
    make_zip(archive, {"src/a.cpp": "int main() {}"})
    out = tmp_path / "out"
    out.mkdir()
    (out / "keep.txt").write_text("keep")
    with pytest.raises(SourceArchiveError):
        ingest_bbrl_archive(archive, out, commit_sha=SHA)
