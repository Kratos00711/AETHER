import importlib.util
import json
from pathlib import Path
import pytest

P = Path(__file__).resolve().parents[1] / "experiments" / "uct_checkpointed_replication_v644.py"
spec = importlib.util.spec_from_file_location("v644", P)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def valid_payload():
    keys = [(r, [prefix, action]) for r in range(8) for prefix in ("0", "1") for action in ("LEFT", "RIGHT")]
    return {"experiment": mod.EXPERIMENT, "config_sha256": "abc",
            "candidate_records": [{"replicate": r, "leaf_key": leaf} for r, leaf in keys],
            "policy_map_records": [{"replicate": r, "leaf_key": leaf} for r, leaf in keys]}


def test_atomic_checkpoint_round_trip(tmp_path):
    p = tmp_path / "unit.json"
    mod.atomic_write_json(p, valid_payload())
    assert mod.verify_unit(p, "abc")["experiment"] == mod.EXPERIMENT
    assert not list(tmp_path.glob("*.tmp"))


def test_rejects_incomplete_unit(tmp_path):
    p = tmp_path / "bad.json"
    data = valid_payload()
    data["candidate_records"] = data["candidate_records"][:-1]
    p.write_text(json.dumps(data))
    with pytest.raises(ValueError, match="Incomplete"):
        mod.verify_unit(p)


def test_rejects_duplicate_candidate_keys(tmp_path):
    p = tmp_path / "dup.json"
    data = valid_payload()
    data["candidate_records"][-1] = data["candidate_records"][0]
    p.write_text(json.dumps(data))
    with pytest.raises(ValueError, match="Duplicate"):
        mod.verify_unit(p)


def test_manifest_refuses_configuration_drift(tmp_path):
    mod.initialize_manifest(tmp_path)
    m = json.loads((tmp_path / "manifest.json").read_text())
    m["config_sha256"] = "tampered"
    (tmp_path / "manifest.json").write_text(json.dumps(m))
    with pytest.raises(ValueError, match="configuration mismatch"):
        mod.initialize_manifest(tmp_path)


def test_seed_namespace_is_unique_for_representative_grid():
    seeds = set()
    for d in mod.DEPTHS:
        for mi, model in enumerate(mod.MODELS):
            for wi in (0, 1, 95):
                for ci in range(3):
                    for ki in range(4):
                        for ri in range(8):
                            s = mod.search_seed(d, mi, wi, ci, ki, ri)
                            assert s not in seeds
                            seeds.add(s)


def test_orphaned_atomic_unit_can_be_registered_after_crash(tmp_path):
    mod.initialize_manifest(tmp_path)
    payload = valid_payload()
    payload.update({"unit_id": "synthetic", "elapsed_seconds": 0.1})
    p = tmp_path / "depth_3" / "unit.json"
    mod.atomic_write_json(p, payload)
    mod.register_verified_checkpoint(p, tmp_path, payload)
    manifest = json.loads((tmp_path / "manifest.json").read_text())
    assert "synthetic" in manifest["completed_units"]
    assert manifest["completed_units"]["synthetic"]["candidate_records"] == 32


def test_real_unit_is_idempotent_and_checkpointed(tmp_path):
    first = mod.run_unit(3, "correlated_gaussian", 0, 0, checkpoint_root=tmp_path)
    second = mod.run_unit(3, "correlated_gaussian", 0, 0, checkpoint_root=tmp_path)
    assert first["unit_id"] == second["unit_id"]
    assert len(second["candidate_records"]) == 32
    manifest = json.loads((tmp_path / "manifest.json").read_text())
    assert len(manifest["completed_units"]) == 1
