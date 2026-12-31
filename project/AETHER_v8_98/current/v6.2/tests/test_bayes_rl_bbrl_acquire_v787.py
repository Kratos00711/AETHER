import io, json, zipfile
from pathlib import Path
import pytest
from aether_v6.bayes_rl_bbrl_acquire_v787 import acquire_bbrl_source, AcquisitionError
from aether_v6.bayes_rl_sboss_cli_regression_v787 import parse_sboss_options

SHA = "0123456789abcdef0123456789abcdef01234567"

class FakeResponse:
    def __init__(self, data, url): self.data, self.url = data, url
    def read(self, n=-1): return self.data if n < 0 else self.data[:n]
    def geturl(self): return self.url
    def __enter__(self): return self
    def __exit__(self, *args): return False


def test_commit_is_resolved_before_sha_addressed_archive_and_ingested(tmp_path):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr("BBRL/src/BFS3Agent.cpp", "class BFS3Agent {};")
        z.writestr("BBRL/src/SBOSSAgent.cpp", "class SBOSSAgent {};")
        z.writestr("BBRL/src/BEBAgent.cpp", "class BEBAgent {};")
    archive = b.getvalue()
    seen = []
    def opener(req, timeout=30):
        seen.append(req.full_url)
        if "/commits/master" in req.full_url:
            return FakeResponse(json.dumps({"sha": SHA}).encode(), req.full_url)
        assert SHA in req.full_url
        return FakeResponse(archive, "https://codeload.github.com/mcastron/BBRL/legacy.zip/" + SHA)
    out = tmp_path / "source"
    result = acquire_bbrl_source(out, opener=opener)
    assert len(seen) == 2
    assert SHA in seen[1]
    assert result["resolved_commit_sha"] == SHA
    assert result["cpp_source_count"] == 3
    assert result["native_semantic_parity_established"] is False
    assert (out / "AETHER_BBRL_SOURCE_INGEST_MANIFEST_v786.json").is_file()


def test_rejects_non_sha_api_response(tmp_path):
    def opener(req, timeout=30):
        return FakeResponse(b'{"sha":"master"}', req.full_url)
    with pytest.raises(AcquisitionError):
        acquire_bbrl_source(tmp_path / "source", opener=opener)


def test_rejects_untrusted_archive_redirect(tmp_path):
    def opener(req, timeout=30):
        if "/commits/master" in req.full_url:
            return FakeResponse(json.dumps({"sha": SHA}).encode(), req.full_url)
        return FakeResponse(b"x", "https://evil.example/archive.zip")
    with pytest.raises(AcquisitionError):
        acquire_bbrl_source(tmp_path / "source", opener=opener)


def test_sboss_delta_and_cap_flags_are_independent():
    parsed = parse_sboss_options(["--delta", "0.125", "--C", "17"])
    assert parsed == {"delta": 0.125, "C": 17}

@pytest.mark.parametrize("argv", [
    ["--delta", "9", "--C", "0"],
    ["--delta", "-0.1", "--C", "9"],
])
def test_sboss_cli_fixture_rejects_invalid_values(argv):
    with pytest.raises(SystemExit):
        parse_sboss_options(argv)
