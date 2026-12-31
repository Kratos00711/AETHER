import hashlib
import json
from pathlib import Path


def test_official_bbrl_supplements_are_preserved_and_hash_verified():
    workspace = Path(__file__).resolve().parents[3]
    evidence = workspace / "external_evidence" / "BBRL"
    metadata = json.loads(
        (evidence / "BBRL_supplement_intake_metadata_v8_92.json").read_text()
    )
    assert metadata["checkpoint"] == "v8.92"
    assert metadata["active_branch"] == "current/v6.2"
    assert len(metadata["supplements"]) == 3
    for item in metadata["supplements"]:
        path = evidence / item["file"]
        assert path.is_file()
        assert path.stat().st_size == item["bytes"]
        assert hashlib.sha256(path.read_bytes()).hexdigest() == item["sha256"]
