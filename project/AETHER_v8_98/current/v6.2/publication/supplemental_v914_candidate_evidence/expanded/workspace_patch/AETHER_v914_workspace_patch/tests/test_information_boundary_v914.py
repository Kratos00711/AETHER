"""v9.14 information-boundary tests for the corrected Track B v4 replication.

Policy-visible values must be functions of public observations only. The latent
quality regime may be read only by environment/audit code. These tests also check
that the detector would flag the original latent-conditioned G1/H2 evaluators.
Not covered: the original G4 evaluator (not reconstructed here).
"""
import ast
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "publication/v9_13_independent_scientific_audit/run_independent_replication.py"
_spec = importlib.util.spec_from_file_location("v913_replication", AUDIT)
M = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(M)

LATENT = {"high", "latent", "quality", "latent_quality", "z"}
PLANNER = ["posterior", "term_acc", "inc_value", "exact_bellman_after_screen", "adaptive", "allocation_choices"]


def _func(name):
    tree = ast.parse(AUDIT.read_text())
    return next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == name)


def test_planner_functions_do_not_take_or_read_latent_names():
    for name in PLANNER:
        node = _func(name)
        params = {a.arg for a in node.args.args}
        used = {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}
        assert not (params & LATENT), (name, params)
        assert not (used & LATENT), (name, used & LATENT)


def _pairs(limit=60):
    """Seed pairs with the same public screen result but different latent regime."""
    by_pos = {True: {}, False: {}}
    for seed in range(1, 4000):
        high, pos = M.sample_high_screen(seed)
        by_pos[pos].setdefault(high, seed)
    return [(by_pos[p][True], by_pos[p][False]) for p in (True, False)]


def depends_on_latent(value_fn):
    for s_high, s_low in _pairs():
        assert M.sample_high_screen(s_high)[1] == M.sample_high_screen(s_low)[1]
        assert M.sample_high_screen(s_high)[0] != M.sample_high_screen(s_low)[0]
        if value_fn(s_high) != value_fn(s_low):
            return True
    return False


def original_g1_candidate(seed):
    """Reconstruction of the original frozen G1 candidate: 0.5 + 0.5*bias(high)^2."""
    high, _ = M.sample_high_screen(seed)
    bias = 2 * (M.QH if high else M.QL) - 1
    return 0.5 + 0.5 * bias * bias


def original_h2_adaptive_net(seed):
    high, pos = M.sample_high_screen(seed)
    bias = 2 * (M.QH if high else M.QL) - 1
    full = 0.5 + 0.5 * bias * bias
    use = M.adaptive(pos)
    return (full if use else 0.5) - (3 if use else 1) * M.COST


def test_corrected_g1_candidate_is_invariant_to_latent_regime():
    assert depends_on_latent(lambda s: M.g1(s)["candidate_expected_accuracy"]) is False


def test_corrected_h2_policy_values_are_invariant_to_latent_regime():
    for key in ("adaptive_net", "fixed3_net", "adaptive_continues", "adaptive_queries"):
        assert depends_on_latent(lambda s, k=key: M.h2(s)[k]) is False, key


def test_detector_flags_the_original_latent_conditioned_evaluators():
    assert depends_on_latent(original_g1_candidate) is True
    assert depends_on_latent(original_h2_adaptive_net) is True


def test_allocation_mutation_changes_environment_returns_but_not_choices():
    changed_returns = False
    for seed in range(1, 200):
        high, pos = M.g3root(seed)
        base = M.allocation_choices(pos)
        mutated = tuple(not h for h in high)  # flip every latent regime, keep public screens
        assert M.allocation_choices(pos) == base
        if M.returns(high, base[0]) != M.returns(mutated, base[0]):
            changed_returns = True
    assert changed_returns, "environment returns never depended on the latent regime"
