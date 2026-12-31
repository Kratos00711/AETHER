import importlib.util
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / 'experiments' / 'uct_frozen_parameter_replication_v634.py'
spec = importlib.util.spec_from_file_location('v634_replication', SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

def test_v633_selected_parameters_are_frozen_unchanged():
    assert mod.FROZEN[(3, 'correlated_gaussian')] == float(mod.np.sqrt(2.0))
    assert mod.FROZEN[(3, 'uncorrelated_uniform')] == 0.5
    assert mod.FROZEN[(4, 'correlated_gaussian')] == 2.0
    assert mod.FROZEN[(4, 'uncorrelated_uniform')] == 0.5

def test_replication_world_seeds_are_disjoint_from_v633_ranges():
    # v6.33 used tuning bases 1,337,000 and held-out bases 2,337,000,
    # plus evaluation RNG bases 3,400,000 and 4,400,000.
    seeds = [mod.seed_world(d, mi, wi)
             for d in mod.DEPTHS for mi in range(len(mod.MODELS))
             for wi in range(mod.WORLDS)]
    assert len(seeds) == len(set(seeds))
    assert min(seeds) > 73_000_000

def test_design_budget_and_grid_are_fixed():
    assert mod.WORLDS == 24
    assert mod.GRID == (0.5, float(mod.np.sqrt(2.0)), 2.0)
    assert mod.FALLBACK == 'left'
