import importlib.util
import math
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HARD = ROOT / "publication/v9_14_release_hardening"


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


A = _load(HARD / "analytic_trackb.py", "analytic_trackb")
R = _load(ROOT / "publication/v9_13_independent_scientific_audit/run_independent_replication.py", "v913_rep")


def test_single_project_closed_forms_match_published_constants():
    s = A.single_project()
    assert math.isclose(s["V_BA"], 0.7402, abs_tol=5e-5)
    assert math.isclose(s["EVPI"], 0.2598, abs_tol=5e-5)
    assert math.isclose(s["R_comp"], 0.2402, abs_tol=5e-5)
    assert math.isclose(s["EVPI"] + s["R_comp"], s["R_total"], abs_tol=1e-12)


def test_screen_conditioned_values_match_independent_bellman():
    for pos in (True, False):
        p = A.posterior_high(pos)
        assert math.isclose(A.terminal_accuracy(p, 0.99, 0.51), R.exact_bellman_after_screen(pos), abs_tol=1e-12)
    assert math.isclose(A.terminal_accuracy(A.posterior_high(True), .99, .51), 0.9562, abs_tol=5e-5)
    assert math.isclose(A.terminal_accuracy(A.posterior_high(False), .99, .51), 0.5242, abs_tol=5e-5)


def test_adaptive_stopping_exact_matches_simulation():
    ex = A.adaptive_stopping()
    assert ex["best_fixed_budget"] == 3 and math.isclose(ex["p_continue"], 0.5)
    diffs = [R.h2(s)["difference_vs_fixed3"] for s in range(1, 20001)]
    mu, se = statistics.mean(diffs), statistics.stdev(diffs) / len(diffs) ** 0.5
    assert abs(mu - ex["advantage_vs_fixed3"]) < 4 * se + 1e-9


def test_allocation_exact_matches_simulation():
    ex = A.allocation_exact()
    rows = [R.g3(s) for s in range(1, 20001)]
    for mine, theirs in (("dynamic", "dynamic"), ("equal_split", "equal"),
                         ("pair_aware_fixed", "fixed_prior"), ("oracle", "oracle")):
        vals = [r[theirs] for r in rows]
        mu, se = statistics.mean(vals), statistics.stdev(vals) / len(vals) ** 0.5
        assert abs(mu - ex[mine]) < 4 * se + 1e-9, (mine, mu, ex[mine], se)


def test_no_information_screen_gives_no_dynamic_advantage_over_pair_aware_fixed():
    ex = A.allocation_exact(sens=0.5)
    assert abs(ex["dynamic_minus_pair_aware_fixed"]) < 1e-12
