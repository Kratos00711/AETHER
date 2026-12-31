import importlib.util
from pathlib import Path
import pytest

SCRIPT = Path(__file__).resolve().parents[1] / 'experiments' / 'uct_heldout_hyperparameter_audit_v633.py'
spec = importlib.util.spec_from_file_location('uct_tuning_v633', SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

def test_tuning_selection_uses_only_supplied_tuning_regrets():
    selected = mod.select_exploration({0.5: [0.2, 0.1], 1.4: [0.05, 0.08], 2.0: [0.2, 0.2]})
    assert selected == 1.4

def test_tuning_selection_tie_breaks_to_smaller_exploration():
    assert mod.select_exploration({2.0: [0.1], 0.5: [0.1], 1.4: [0.2]}) == 0.5

def test_tuning_selection_rejects_empty_candidate_data():
    with pytest.raises(ValueError):
        mod.select_exploration({0.5: [], 1.4: [0.1]})

def test_tuning_and_heldout_seed_ranges_are_disjoint():
    for depth in mod.DEPTHS:
        for mi in range(len(mod.MODELS)):
            a = {mod.world_seed('tuning', depth, mi, i) for i in range(mod.TUNE_WORLDS)}
            b = {mod.world_seed('heldout', depth, mi, i) for i in range(mod.HELDOUT_WORLDS)}
            assert a.isdisjoint(b)
