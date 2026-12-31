import hashlib
import json
from pathlib import Path
import yaml
from scripts.run_phase9_e5_predictive_index import _regime_grid

ROOT = Path(__file__).resolve().parents[1]
MASTER_SHA = "c87ccd47477780c52edd32743353b5bfef6605b5ff6a04ac49ef70dbf0a3e9e6"


def test_p9_configs_are_confirmatory_and_master_plan_bound():
    assert hashlib.sha256((ROOT / "source/TRIAGE_Master_Plan_v1.md").read_bytes()).hexdigest() == MASTER_SHA
    for rel in ["configs/phase9/e1_estimators.yaml", "configs/phase9/e2_think.yaml"]:
        cfg = yaml.safe_load((ROOT / rel).read_text())
        assert cfg["seed_role"] == "confirmatory_test"
        assert cfg["master_plan_sha256"] == MASTER_SHA
    for rel in ["configs/phase9/e4_probe.json", "configs/phase9/e5_predictive_index.json",
                "configs/phase9/e6_shift.json", "configs/phase9/e7_ablations.json"]:
        cfg = json.loads((ROOT / rel).read_text())
        assert cfg["seed_role"] == "confirmatory_test"
        assert cfg["master_plan_sha256"] == MASTER_SHA


def test_p9_uses_policy_holdout_not_seen_in_p0_p7_development():
    old_development = {
        "aggressive", "defensive", "evasive", "counter", "random", "reactive_counter",
        "shift_aggressive_to_evasive", "shift_defensive_to_aggressive", "heldout_unseen",
    }
    e2 = yaml.safe_load((ROOT / "configs/phase9/e2_think.yaml").read_text())
    assert set(e2["heldout_test_policies"]).isdisjoint(old_development)
    e5 = json.loads((ROOT / "configs/phase9/e5_predictive_index.json").read_text())
    assert set(e5["test_only_policy_split"]["heldout_policies"]).isdisjoint(old_development)
    assert set(e5["test_only_policy_split"]["train_policies"]).isdisjoint(old_development)


def test_h5_has_at_least_100_heldout_regimes_and_separate_development_set():
    cfg = json.loads((ROOT / "configs/phase9/e5_predictive_index.json").read_text())
    regimes = _regime_grid(cfg)
    assert len(regimes) == 240
    assert sum(r["split"] == "heldout_test" for r in regimes) == 120
    assert sum(r["split"] == "train_dev" for r in regimes) == 120
    assert cfg["evaluation_replicates_per_regime"] == 30


def test_h3_sample_sizes_and_equal_wallclock_are_separate():
    expected = {4: 117, 16: 117, 64: 117, 256: 40}
    for n, count in expected.items():
        cfg = yaml.safe_load((ROOT / f"configs/phase9/e3_allocator/equal_budget_N{n}.yaml").read_text())
        assert cfg["agent_counts"] == [n]
        assert cfg["n_seeds"] == count
        assert cfg["seed_role"] == "confirmatory_test"
    wall = yaml.safe_load((ROOT / "configs/phase9/e3_allocator/equal_wallclock.yaml").read_text())
    assert wall["agent_counts"] == [4, 16, 64, 256]
    assert wall["n_seeds"] == 30
    assert wall["equal_wallclock_seconds"] == 0.5


def test_p8_freeze_and_p9_runner_enforce_one_shot_seed_use():
    freeze = (ROOT / "scripts/create_phase8_freeze.py").read_text()
    runner = (ROOT / "scripts/run_phase9_all.py").read_text()
    assert "Refusing to overwrite existing P8 test seed manifest" in freeze
    assert "prereg-freeze" in runner
    assert "failed_no_retry" in runner
    assert "P9 usage ledger already exists; test seeds cannot be replayed" in runner


def test_p9_runner_and_new_ids_baseline_are_in_source_tree():
    for rel in ["scripts/run_phase9_all.py", "scripts/run_phase9_e1_estimators.py",
                "scripts/run_phase9_e2_think.py", "scripts/run_phase9_e3_allocator.py",
                "scripts/run_phase9_e4_probe.py", "scripts/run_phase9_e5_predictive_index.py",
                "scripts/run_phase9_e6_shift.py", "scripts/run_phase9_e7_ablations.py",
                "src/aether/planners/ids.py"]:
        assert (ROOT / rel).is_file()
