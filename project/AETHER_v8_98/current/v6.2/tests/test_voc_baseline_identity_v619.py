import warnings
import numpy as np

from aether_v6.voc import GaussianBanditTree, run_hierarchical_ucb, run_uct
from aether_v6.voc_experiment import run_voc_pilot


def _tree():
    return GaussianBanditTree([[0, 1], [2, 3]], [0.0] * 4, [0.2] * 4, 0.1)


def test_hierarchical_ucb_is_explicitly_named_and_returns_budgeted_trace():
    result = run_hierarchical_ucb(_tree(), 5, seed=7)
    assert len(result['selected']) == 5
    assert all(len(item) == 3 for item in result['selected'])


def test_legacy_run_uct_name_warns_and_preserves_behavior():
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter('always')
        legacy = run_uct(_tree(), 4, seed=9)
    modern = run_hierarchical_ucb(_tree(), 4, seed=9)
    assert any(issubclass(w.category, DeprecationWarning) for w in caught)
    assert legacy == modern


def test_pilot_never_labels_custom_heuristic_as_canonical_uct():
    rows = run_voc_pilot([314], budget=1, samples=32)
    methods = {r['method'] for r in rows}
    assert methods == {'static', 'dynamic', 'hierarchical_ucb', 'random'}
    assert 'uct' not in methods
