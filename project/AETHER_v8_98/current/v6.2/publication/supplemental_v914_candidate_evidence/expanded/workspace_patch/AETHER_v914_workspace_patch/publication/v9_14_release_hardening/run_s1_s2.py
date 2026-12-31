#!/usr/bin/env python3
"""Run S1 (pair-aware baseline, exact + simulation cross-check) and S2 (regime map). Verifies the frozen protocol hash first."""
import csv, hashlib, importlib.util, itertools, json, statistics, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
want = json.load(open(HERE / "V9_14_PROTOCOL_HASH.json"))["sha256"]
got = hashlib.sha256((HERE / "V9_14_PROTOCOL.md").read_bytes()).hexdigest()
if want != got:
    sys.exit("Protocol hash mismatch: refusing to run.")

def load(p, n):
    s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
A = load(HERE / "analytic_trackb.py", "analytic_trackb")
R = load(ROOT / "publication/v9_13_independent_scientific_audit/run_independent_replication.py", "v913_rep")
OUT = HERE / "results"; res = {"protocol_sha256": got}

# ---- S1: exact defaults + simulation cross-check on fresh seed family F914
ex = A.allocation_exact()
seeds = range(914000001, 914004097); rows = [R.g3(s) for s in seeds]
cross = {}
for mine, theirs in (("dynamic", "dynamic"), ("equal_split", "equal"), ("pair_aware_fixed", "fixed_prior"), ("oracle", "oracle")):
    v = [r[theirs] for r in rows]; mu = statistics.mean(v); se = statistics.stdev(v) / len(v) ** 0.5
    cross[mine] = {"exact": ex[mine], "mc_mean": mu, "se": se, "abs_diff_over_se": abs(mu - ex[mine]) / se, "pass_4se": abs(mu - ex[mine]) <= 4 * se}
res["S1_exact_defaults"] = ex; res["S1_simulation_cross_check_F914"] = {"n_roots": len(rows), "methods": cross}
res["S1_share_of_dynamic_advantage_over_equal_explained_by_pair_awareness"] = ex["pair_aware_fixed_minus_equal"] / ex["dynamic_minus_equal"]
res["single_project_exact"] = A.single_project(); res["adaptive_exact_default"] = A.adaptive_stopping()
h2 = json.load(open(ROOT / "publication/v9_13_independent_scientific_audit/results/H2_raw.json"))
res["note_h2_raw_keys"] = list(h2.keys())[:12]

# ---- S2: regime map
S = [0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 0.99]; QH = [0.8, 0.9, 0.99]; QL = [0.51, 0.6, 0.7]
C = [0, 0.01, 0.03, 0.05, 0.1, 0.15]
ST = {"default": (1.0, 1.1, 0.9, 1.2), "equal": (1.0, 1.0, 1.0, 1.0), "dispersed": (0.5, 1.0, 1.5, 2.0)}
W = [0.5, 1.0]
alloc_rows = []
for sens, qh, ql, (sn, st), w in itertools.product(S, QH, QL, ST.items(), W):
    a = A.allocation_exact(qh=qh, ql=ql, sens=sens, stakes=st, signal_weight=w)
    alloc_rows.append({"sens": sens, "q_high": qh, "q_low": ql, "stakes": sn, "signal_weight": w, **{k: a[k] for k in a}})
stop_rows = []
for sens, qh, ql, c in itertools.product(S, QH, QL, C):
    a = A.adaptive_stopping(qh=qh, ql=ql, sens=sens, cost=c); sp = A.single_project(qh, ql)
    stop_rows.append({"sens": sens, "q_high": qh, "q_low": ql, "cost": c, "R_comp": sp["R_comp"], "EVPI": sp["EVPI"],
                      "adaptive_net": a["adaptive_net"], "best_fixed_budget": a["best_fixed_budget"], "best_fixed_net": a["best_fixed_net"],
                      "advantage_vs_best_fixed": a["advantage_vs_best_fixed"], "p_continue": a["p_continue"]})
for name, rows_ in (("s2_allocation_regime_map.csv", alloc_rows), ("s2_stopping_regime_map.csv", stop_rows)):
    with open(OUT / name, "w", newline="") as f:
        w_ = csv.DictWriter(f, fieldnames=list(rows_[0].keys())); w_.writeheader(); w_.writerows(rows_)

# ---- prediction checks (reported whether they pass or not)
def mono(rows_, key, by):
    groups = {}
    for r in rows_: groups.setdefault(tuple(r[k] for k in by), []).append(r)
    return all(all(b[key] >= a[key] - 1e-12 for a, b in zip(sorted(g, key=lambda r: r["sens"]), sorted(g, key=lambda r: r["sens"])[1:])) for g in groups.values())
pred = {}
pred["P1_pair_aware_beats_equal_at_default"] = {"value": ex["pair_aware_fixed_minus_equal"], "holds": ex["pair_aware_fixed_minus_equal"] > 0,
    "fraction_of_grid_points_positive": sum(r["pair_aware_fixed_minus_equal"] > 0 for r in alloc_rows) / len(alloc_rows)}
pred["P2_dynamic_ge_pair_aware_everywhere"] = {"min_difference": min(r["dynamic_minus_pair_aware_fixed"] for r in alloc_rows),
    "holds": min(r["dynamic_minus_pair_aware_fixed"] for r in alloc_rows) >= -1e-12}
at_half = [r for r in alloc_rows if r["sens"] == 0.5]
pred["P3_zero_at_sens_half_and_monotone"] = {"max_abs_at_sens_0.5": max(abs(r["dynamic_minus_pair_aware_fixed"]) for r in at_half),
    "monotone_non_decreasing_in_sens": mono(alloc_rows, "dynamic_minus_pair_aware_fixed", ("q_high", "q_low", "stakes", "signal_weight"))}
pred["P3_zero_at_sens_half_and_monotone"]["holds"] = pred["P3_zero_at_sens_half_and_monotone"]["max_abs_at_sens_0.5"] < 1e-12 and pred["P3_zero_at_sens_half_and_monotone"]["monotone_non_decreasing_in_sens"]
sp_vals = {(qh, ql): A.single_project(qh, ql)["R_comp"] for qh in QH for ql in QL}
inc_qh = all(sp_vals[(QH[i + 1], ql)] > sp_vals[(QH[i], ql)] for ql in QL for i in range(len(QH) - 1))
inc_ql = all(sp_vals[(qh, QL[i + 1])] > sp_vals[(qh, QL[i])] for qh in QH for i in range(len(QL) - 1))
pred["P4_Rcomp_closed_form_and_increasing"] = {"closed_form_default": A.single_project()["R_comp"], "increasing_in_q_high": inc_qh, "increasing_in_q_low": inc_ql, "holds": inc_qh and inc_ql}
def adv(c, sens=0.95, qh=0.99, ql=0.51): return A.adaptive_stopping(qh=qh, ql=ql, sens=sens, cost=c)["advantage_vs_best_fixed"]
pred["P5_adaptive_advantage_sign_pattern"] = {"cost_0": adv(0.0), "cost_0.03": adv(0.03), "cost_0.15": adv(0.15),
    "holds": abs(adv(0.0)) < 1e-12 and adv(0.03) > 0 and adv(0.15) < 0}
res["predictions"] = pred
mat = lambda rows_, k: sum(abs(r[k]) >= 0.02 for r in rows_) / len(rows_)
res["S2_summary"] = {"n_allocation_grid_points": len(alloc_rows), "n_stopping_grid_points": len(stop_rows),
    "fraction_alloc_points_dynamic_minus_pair_aware_material_ge_0.02": mat(alloc_rows, "dynamic_minus_pair_aware_fixed"),
    "fraction_alloc_points_pair_aware_minus_equal_material_ge_0.02": mat(alloc_rows, "pair_aware_fixed_minus_equal"),
    "max_dynamic_minus_pair_aware": max(r["dynamic_minus_pair_aware_fixed"] for r in alloc_rows),
    "fraction_stopping_points_advantage_gt_0.01": sum(r["advantage_vs_best_fixed"] > 0.01 for r in stop_rows) / len(stop_rows),
    "fraction_stopping_points_advantage_negative": sum(r["advantage_vs_best_fixed"] < -1e-12 for r in stop_rows) / len(stop_rows),
    "fraction_stopping_points_zero": sum(abs(r["advantage_vs_best_fixed"]) <= 1e-12 for r in stop_rows) / len(stop_rows),
    "min_R_comp_on_grid": min(r["R_comp"] for r in stop_rows), "max_R_comp_on_grid": max(r["R_comp"] for r in stop_rows)}
(OUT / "s1_s2_results.json").write_text(json.dumps(res, indent=1, sort_keys=True))

# ---- figures
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 2, figsize=(8.2, 3.2))
d = [r for r in alloc_rows if r["q_high"] == 0.99 and r["q_low"] == 0.51 and r["stakes"] == "default" and r["signal_weight"] == 0.5]
for k, lab in (("dynamic_minus_equal", "dynamic - equal"), ("pair_aware_fixed_minus_equal", "pair-aware fixed - equal"), ("dynamic_minus_pair_aware_fixed", "dynamic - pair-aware fixed")):
    ax[0].plot([r["sens"] for r in d], [r[k] for r in d], "o-", label=lab)
ax[0].set_xlabel("screen sensitivity"); ax[0].set_ylabel("exact expected return difference"); ax[0].legend(frameon=False, fontsize=7)
for sens in (0.7, 0.95):
    e = [r for r in stop_rows if r["sens"] == sens and r["q_high"] == 0.99 and r["q_low"] == 0.51]
    ax[1].plot([r["cost"] for r in e], [r["advantage_vs_best_fixed"] for r in e], "s-", label=f"sensitivity {sens}")
ax[1].axhline(0, color="k", lw=.8); ax[1].set_xlabel("cost per query"); ax[1].set_ylabel("adaptive - best fixed budget"); ax[1].legend(frameon=False, fontsize=7)
fig.tight_layout(); fig.savefig(OUT / "fig_s1_s2_exact.png", dpi=170)
print(json.dumps({k: res[k] for k in ("S1_exact_defaults", "S1_share_of_dynamic_advantage_over_equal_explained_by_pair_awareness", "predictions", "S2_summary")}, indent=1))
print(json.dumps(res["S1_simulation_cross_check_F914"], indent=1))
