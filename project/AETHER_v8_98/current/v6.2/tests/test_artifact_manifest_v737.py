import hashlib, json
import pytest
from aether_v6.artifact_manifest_v737 import build_artifact_manifest, verify_artifact_manifest

def test_manifest_binds_artifact_bytes_and_paths(tmp_path):
 (tmp_path/"evidence.txt").write_text("calibration evidence")
 manifest=build_artifact_manifest(tmp_path,["evidence.txt"])
 assert verify_artifact_manifest(manifest,tmp_path)["entries_verified"]==1
 (tmp_path/"evidence.txt").write_text("tampered")
 with pytest.raises(ValueError,match="content mismatch"): verify_artifact_manifest(manifest,tmp_path)

def test_manifest_rejects_path_traversal_and_duplicate_paths(tmp_path):
 with pytest.raises(ValueError,match="unsafe artifact path"): build_artifact_manifest(tmp_path,["../secret"])
 (tmp_path/"x").write_text("x")
 m=build_artifact_manifest(tmp_path,["x"])
 m["entries"].append(dict(m["entries"][0]))
 payload={k:v for k,v in m.items() if k!="manifest_sha256"}
 m["manifest_sha256"]=hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
 with pytest.raises(ValueError,match="duplicate"): verify_artifact_manifest(m,tmp_path)
