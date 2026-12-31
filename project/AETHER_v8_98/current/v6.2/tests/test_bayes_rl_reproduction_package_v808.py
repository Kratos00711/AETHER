import json,pytest
from pathlib import Path
from aether_v6.bayes_rl_reproduction_package_v808 import build_manifest,verify_manifest,compare_independent_rerun,canonical_sha256
def make(root):
    (root/"result.json").write_text('{"x":1}\n'); return build_manifest(run_id="r1",configuration={"method":"BEB-KN"},case_set={"cases":[1]},seed_schedule=[1,2],artifacts={"result.json":__import__('hashlib').sha256((root/"result.json").read_bytes()).hexdigest()})
def test_manifest_verify(tmp_path):
    m=make(tmp_path); assert verify_manifest(m,tmp_path)["valid"]
def test_tamper_detected(tmp_path):
    m=make(tmp_path); (tmp_path/"result.json").write_text("tampered")
    with pytest.raises(ValueError): verify_manifest(m,tmp_path)
def test_manifest_tamper_detected(tmp_path):
    m=make(tmp_path); m["run_id"]="changed"
    with pytest.raises(ValueError): verify_manifest(m,tmp_path)
def test_missing_artifact(tmp_path):
    m=make(tmp_path); (tmp_path/"result.json").unlink()
    with pytest.raises(ValueError): verify_manifest(m,tmp_path)
def test_seed_duplicates_rejected(tmp_path):
    with pytest.raises(ValueError): build_manifest(run_id="r",configuration={},case_set={},seed_schedule=[1,1],artifacts={"x":"a"*64})
def test_unsafe_path_rejected():
    with pytest.raises(ValueError): build_manifest(run_id="r",configuration={},case_set={},seed_schedule=[1],artifacts={"../x":"a"*64})
def test_digest_format_rejected():
    with pytest.raises(ValueError): build_manifest(run_id="r",configuration={},case_set={},seed_schedule=[1],artifacts={"x":"bad"})
def test_independent_manifest_identity(tmp_path):
    x=make(tmp_path)
    assert compare_independent_rerun(x,x)["exact_manifest_equivalence"]
def test_identity_difference_detected(tmp_path):
    x=make(tmp_path); y=dict(x); y["case_set"]={"cases":[2]}; y["case_set_sha256"]=canonical_sha256(y["case_set"]); y["manifest_sha256"]=canonical_sha256({k:v for k,v in y.items() if k!="manifest_sha256"})
    assert not compare_independent_rerun(x,y)["exact_manifest_equivalence"]
def test_artifact_path_symlink_escape_rejected(tmp_path):
    outside=tmp_path.parent/"outside-aether"; outside.write_text("x")
    (tmp_path/"link").symlink_to(outside)
    import hashlib
    m=build_manifest(run_id="r",configuration={},case_set={},seed_schedule=[1],artifacts={"link":hashlib.sha256(b"x").hexdigest()})
    with pytest.raises(ValueError): verify_manifest(m,tmp_path)


def test_native_identity_requires_pins():
    with pytest.raises(ValueError): build_manifest(run_id="r",configuration={},case_set={},seed_schedule=[1],artifacts={"x":"a"*64},source_identity={"kind":"native"})
def test_unknown_source_kind_rejected():
    with pytest.raises(ValueError): build_manifest(run_id="r",configuration={},case_set={},seed_schedule=[1],artifacts={"x":"a"*64},source_identity={"kind":"mystery"})
def test_compare_requires_valid_manifest_digest(tmp_path):
    m=make(tmp_path); other=dict(m); other["manifest_sha256"]="0"*64
    with pytest.raises(ValueError): compare_independent_rerun(m,other)
