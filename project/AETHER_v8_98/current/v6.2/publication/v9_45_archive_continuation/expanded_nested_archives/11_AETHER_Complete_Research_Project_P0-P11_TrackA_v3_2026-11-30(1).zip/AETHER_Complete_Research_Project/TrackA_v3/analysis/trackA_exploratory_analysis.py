#!/usr/bin/env python3
"""Track A exploratory analyses (NOT preregistered, NOT P9 test seeds).

Usage:  REPO=/path/to/AETHER_Research python trackA_exploratory_analysis.py
Needs:  numpy scipy pandas matplotlib, and the AETHER repo on PYTHONPATH (src/).
All randomness is seeded. Outputs: trackA_results.json, three CSV tables, and three PNG figures.
"""
import json, os, sys
import numpy as np, pandas as pd
from scipy.stats import spearmanr, kendalltau, rankdata, qmc
from scipy.special import gammaincinv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

REPO = os.environ.get("REPO", ".")
OUT = os.environ.get("OUT", ".")
FIG = os.environ.get("FIG", os.path.join(os.path.dirname(OUT), "figures"))
os.makedirs(OUT, exist_ok=True)
os.makedirs(FIG, exist_ok=True)
sys.path.insert(0, os.path.join(REPO, "src"))
from triage.envs.arena_n import PAYOFF
from triage.models.dirichlet_model import DirichletOpponentModel
from triage.planners.triage_policy import estimate_decomposition

P = np.asarray(PAYOFF, float)
RANGE = float(P.max() - P.min())          # 7.0
res = {"analysis_status": "EXPLORATORY_POST_HOC_ONLY", "p9_seed_policy": "No P9 test seeds read, replayed, or consumed by this script.",
       "payoff_range": RANGE, "seeds": {"posteriors": 20261130, "rollouts": 20261131, "h1": 20261132,
       "h1_states": 20261133, "bootstrap": 20261134, "qmc_oracle_base": 20261135}}

# ---------------------------------------------------------------- posteriors
def make_posteriors(n, seed):
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(n):
        m = DirichletOpponentModel()
        skew = rng.dirichlet(np.ones(5) * rng.uniform(0.3, 3.0), size=6)
        nobs = rng.integers(0, 41, size=6)
        for a in range(6):
            m.counts[a] = rng.multinomial(int(nobs[a]), skew[a])
        out.append(m)
    return out

# ------------------------------------------- Analysis 1: what the budget buys
def rollout_stats(p, n_per_arm, reps, rng):
    """Rollout-greedy vs exact: returns (R_comp, agreement) averaged over reps.
    Outcome counts per arm are multinomial(n, p[a]); mean reward = counts @ PAYOFF[a] / n.
    Distribution is identical to drawing n i.i.d. outcomes per arm."""
    q = np.einsum("ij,ij->i", p, P)
    aB = int(np.argmax(q))
    est = np.empty((reps, 6))
    for a in range(6):
        c = rng.multinomial(n_per_arm, p[a], size=reps)
        est[:, a] = c @ P[a] / n_per_arm
    ach = np.argmax(est, axis=1)
    return float(np.mean(q[aB] - q[ach])), float(np.mean(ach == aB))

post = make_posteriors(300, res["seeds"]["posteriors"])
rng = np.random.default_rng(res["seeds"]["rollouts"])
budgets = [2, 4, 8, 16, 32, 64, 128, 256]
A1 = {"per_arm_rollouts": budgets, "total_simulations": [6 * b for b in budgets],
      "mean_rcomp_normalized": [], "agreement_with_exact": [], "mean_evpi_normalized": None,
      "exact_greedy_rcomp_normalized": 0.0, "exact_greedy_total_regret_normalized": None,
      "n_posteriors": len(post), "posterior_level_bootstrap_95ci_rcomp": [],
      "posterior_level_bootstrap_95ci_agreement": [],
      "interpretation": "Independent synthetic posterior states; not a re-analysis of E2/E3/E5."}
evpis = []
for i, m in enumerate(post):
    d = estimate_decomposition(m, n_models=2048, rollout_count=8, seed=20262000 + i, n_rollout_replicates=8)
    evpis.append(d.raw_evpi)
evpis = np.asarray(evpis)
posterior_rcomp = []
posterior_agreement = []
for b in budgets:
    r, ag = zip(*[rollout_stats(m.mean(), b, 400, rng) for m in post])
    posterior_rcomp.append(np.asarray(r, float) / RANGE)
    posterior_agreement.append(np.asarray(ag, float))
    A1["mean_rcomp_normalized"].append(float(np.mean(r) / RANGE))
    A1["agreement_with_exact"].append(float(np.mean(ag)))
    brng = np.random.default_rng(res["seeds"]["bootstrap"] + b)
    boot_idx = brng.integers(0, len(post), size=(4000, len(post)))
    rb = posterior_rcomp[-1][boot_idx].mean(axis=1)
    ab = posterior_agreement[-1][boot_idx].mean(axis=1)
    A1["posterior_level_bootstrap_95ci_rcomp"].append([float(np.quantile(rb, .025)), float(np.quantile(rb, .975))])
    A1["posterior_level_bootstrap_95ci_agreement"].append([float(np.quantile(ab, .025)), float(np.quantile(ab, .975))])
A1["mean_evpi_normalized"] = float(evpis.mean() / RANGE)
A1["exact_greedy_total_regret_normalized"] = A1["mean_evpi_normalized"]   # identity: exact greedy has R_comp = 0
# cross-check against the repository's own estimator (should agree within Monte Carlo error)
chk_mine, chk_repo = [], []
for i, m in enumerate(post[:20]):
    chk_mine.append(rollout_stats(m.mean(), 16, 1000, np.random.default_rng(20261136 + i))[0])
    chk_repo.append(estimate_decomposition(m, n_models=128, rollout_count=16, seed=20261200 + i,
                                           n_rollout_replicates=1000).computational_regret)
A1["crosscheck_rcomp_per_arm16_mine_vs_repo"] = {
    "mine_mean": float(np.mean(chk_mine)), "repo_mean": float(np.mean(chk_repo)),
    "max_abs_diff_over_20_posteriors": float(np.max(np.abs(np.array(chk_mine) - np.array(chk_repo))))}
A1["exact_greedy_total_regret_normalized"] = A1["mean_evpi_normalized"]
A1["exact_greedy_simulation_count"] = 0
A1["exact_greedy_cpu_cost_note"] = "Zero Monte Carlo rollout simulations; exact posterior-mean Q evaluation still consumes CPU time. No wall-clock equivalence is implied."
res["analysis1_budget_buys"] = A1
res["analysis1_r1_scope"] = {
    "status": "SEPARATE_EXPLORATORY_SYNTHETIC_DIAGNOSTIC",
    "original_p9_reanalysis": "NOT_POSSIBLE_FROM_ARCHIVED_RECORDS",
    "reason": "E2 records contain episode-level aggregate outcomes; E3 records contain run-level aggregates; E5 records contain regime/episode summaries. None stores per-decision posterior parameters or exact-Q vectors required to reconstruct B1 actions.",
    "gap_vanishing_fraction_for_e2_e3_e5": "NOT_ESTIMABLE_FROM_PRESERVED_OUTPUTS",
    "seed_policy": "Fresh deterministic synthetic RNG seeds listed in this results file; no P9 test seed family is used."
}

# --------------------------------------------- Analysis 2: EVPI scaling with M
rng = np.random.default_rng(res["seeds"]["h1"])
Ms = [4, 8, 16, 32, 64, 128, 256, 512, 1024]
npost, REPS = 20, 80
QMC_POWER, QMC_SCRAMBLES = 14, 4
qmc_ref_se = []
sq = {M: [] for M in Ms}

# Randomized Sobol quadrature over the 30 independent Gamma variates whose
# row-wise normalization gives the six independent Dirichlet posterior rows.
def qmc_evpi_reference(model, seed):
    alpha = model.parameters()
    estimates = []
    n_qmc = 2 ** QMC_POWER
    for scramble in range(QMC_SCRAMBLES):
        u = qmc.Sobol(d=30, scramble=True, seed=seed + scramble).random_base2(QMC_POWER)
        u = np.clip(u, np.finfo(float).eps, 1.0 - np.finfo(float).eps)
        theta = np.empty((n_qmc, 6, 5), dtype=float)
        for a in range(6):
            g = gammaincinv(alpha[a][None, :], u[:, 5*a:5*(a+1)])
            theta[:, a, :] = g / g.sum(axis=1, keepdims=True)
        max_q = np.einsum("nij,ij->ni", theta, P).max(axis=1)
        estimates.append(float(max_q.mean()))
    estimates = np.asarray(estimates)
    qbar = np.einsum("ij,ij->i", model.mean(), P)
    ref = float(estimates.mean() - qbar.max())
    se = float(estimates.std(ddof=1) / np.sqrt(QMC_SCRAMBLES))
    return ref, se

for pi, m in enumerate(make_posteriors(npost, res["seeds"]["h1_states"])):
    qbar = np.einsum("ij,ij->i", m.mean(), P)
    ref, ref_se = qmc_evpi_reference(m, res["seeds"]["qmc_oracle_base"] + pi * 10)
    qmc_ref_se.append(ref_se)
    for M in Ms:
        # Vectorized independent Monte Carlo replicates; same estimator, less overhead.
        th = m.sample(M * REPS, rng).reshape(REPS, M, 6, 5)
        q_draws = np.einsum("rmij,ij->rmi", th, P)
        ests = q_draws.max(axis=2).mean(axis=1) - qbar.max()
        sq[M].append(float(np.mean((ests - ref) ** 2)))
rmse = {M: float(np.sqrt(np.mean(sq[M])) / RANGE) for M in Ms}
slope = float(np.polyfit(np.log(Ms), np.log([rmse[M] for M in Ms]), 1)[0])
res["analysis2_evpi_scaling"] = {
    "M": Ms, "rmse_normalized_by_payoff_range": [rmse[M] for M in Ms], "loglog_slope": slope,
    "reference_method": "Randomized Sobol quadrature over independent Gamma transforms of the six Dirichlet rows; 4 independent scrambles per posterior, 2^16 points per scramble.",
    "qmc_points_per_posterior": int(QMC_SCRAMBLES * 2**QMC_POWER),
    "max_qmc_reference_se_raw": float(max(qmc_ref_se)), "median_qmc_reference_se_raw": float(np.median(qmc_ref_se)),
    "n_posteriors": npost, "replicates_per_M_per_posterior": REPS,
    "extrapolated_M_for_rmse_0.01": float(64 * (rmse[64] / 0.01) ** 2),
    "note": "Exploratory Arena-N one-step setting; normalized by Arena payoff range (7.0). Randomized QMC is a high-precision numerical reference, not a symbolic closed-form oracle and not directly comparable with E1 (T1 payoff range)."}

# --------------------------------------------------- Analysis 3: H5 re-analysis
d = pd.read_csv(os.path.join(REPO, "results/phase10/H5_HELDOUT_PHASE_DIAGRAM.csv"))
yname = "mean_quality_qualified_savings_fraction"
y = d[yname].to_numpy(float)
crr = d.pilot_crr.to_numpy(float)
rcomp = d.pilot_rcomp.to_numpy(float)
evpi = d.pilot_evpi.to_numpy(float)
shift = d.shifted.to_numpy(bool)

# Vectorized nonparametric bootstrap over the 120 held-out regimes.
B = 4000
brng = np.random.default_rng(res["seeds"]["bootstrap"])
idx = brng.integers(0, len(d), size=(B, len(d)))
def boot_spearman(x, yy):
    rx = rankdata(x[idx], axis=1).astype(float)
    ry = rankdata(yy[idx], axis=1).astype(float)
    rx -= rx.mean(axis=1, keepdims=True); ry -= ry.mean(axis=1, keepdims=True)
    vals = np.sum(rx * ry, axis=1) / np.sqrt(np.sum(rx * rx, axis=1) * np.sum(ry * ry, axis=1))
    return [float(np.quantile(vals, .025)), float(np.quantile(vals, .975))]
def boot_partial_spearman(x, yy, control):
    rx = rankdata(x[idx], axis=1).astype(float)
    ry = rankdata(yy[idx], axis=1).astype(float)
    rc = rankdata(control[idx], axis=1).astype(float)
    rx -= rx.mean(axis=1, keepdims=True); ry -= ry.mean(axis=1, keepdims=True); rc -= rc.mean(axis=1, keepdims=True)
    bx = np.sum(rx * rc, axis=1) / np.sum(rc * rc, axis=1)
    by = np.sum(ry * rc, axis=1) / np.sum(rc * rc, axis=1)
    ex = rx - bx[:, None] * rc; ey = ry - by[:, None] * rc
    vals = np.sum(ex * ey, axis=1) / np.sqrt(np.sum(ex * ex, axis=1) * np.sum(ey * ey, axis=1))
    return [float(np.quantile(vals, .025)), float(np.quantile(vals, .975))]

def partial_point(x, yy, control):
    rx, ry, rc = rankdata(x), rankdata(yy), rankdata(control)
    rx -= rx.mean(); ry -= ry.mean(); rc -= rc.mean()
    ex = rx - np.dot(rx, rc) / np.dot(rc, rc) * rc
    ey = ry - np.dot(ry, rc) / np.dot(rc, rc) * rc
    return float(np.corrcoef(ex, ey)[0, 1])

one_minus = 1.0 - crr
H5 = {"n_regimes": int(len(d)),
      "spearman_crr_vs_savings": [float(spearmanr(crr, y)[0]), boot_spearman(crr, y)],
      "spearman_1minus_crr_vs_savings": [float(spearmanr(one_minus, y)[0]), boot_spearman(one_minus, y)],
      "kendall_tau_1minus_crr_vs_savings": float(kendalltau(one_minus, y)[0]),
      "spearman_rcomp_vs_savings": [float(spearmanr(rcomp, y)[0]), boot_spearman(rcomp, y)],
      "spearman_evpi_vs_savings": [float(spearmanr(evpi, y)[0]), boot_spearman(evpi, y)],
      "spearman_evpi_vs_rcomp": float(spearmanr(evpi, rcomp)[0]),
      "partial_rank_rcomp_given_evpi": [partial_point(rcomp, y, evpi), boot_partial_spearman(rcomp, y, evpi)],
      "partial_rank_evpi_given_rcomp": [partial_point(evpi, y, rcomp), boot_partial_spearman(evpi, y, rcomp)],
      "frac_crr_exactly_0": float(np.mean(crr == 0)), "frac_crr_exactly_1": float(np.mean(crr == 1)),
      "mean_qq_savings_shifted": float(y[shift].mean()), "mean_qq_savings_not_shifted": float(y[~shift].mean()),
      "spearman_shifted_flag_vs_savings": float(spearmanr(shift.astype(int), y)[0]),
      "note": "Post-hoc, exploratory. Two-sided rank correlations and partial rank correlations; percentile bootstrap resamples the 120 regimes (4000 replicates). No sign or threshold is retroactively treated as confirmatory."}
res["analysis3_h5_reanalysis"] = H5

json.dump(res, open(os.path.join(OUT, "trackA_results.json"), "w"), indent=1)

# ------------------------------------------------------------------ figures
plt.rcParams.update({"font.size": 9})
fig, ax = plt.subplots(1, 2, figsize=(8, 3.2))
lo = np.array(A1["mean_rcomp_normalized"]) - np.array(A1["posterior_level_bootstrap_95ci_rcomp"])[:, 0]
hi = np.array(A1["posterior_level_bootstrap_95ci_rcomp"])[:, 1] - np.array(A1["mean_rcomp_normalized"])
ax[0].errorbar(A1["total_simulations"], A1["mean_rcomp_normalized"], yerr=np.vstack([lo, hi]), fmt="o-", capsize=2, label="rollout-greedy $R_{comp}$ (95% posterior bootstrap CI)")
ax[0].axhline(0, color="k", ls="--", lw=1, label="exact greedy (0 simulations)")
ax[0].set_xscale("log", base=2); ax[0].set_xlabel("total simulations (6 arms)"); ax[0].set_ylabel("normalized $R_{comp}$"); ax[0].legend(frameon=False, loc="upper right", fontsize=7)
alo = np.array(A1["agreement_with_exact"]) - np.array(A1["posterior_level_bootstrap_95ci_agreement"])[:, 0]
ahi = np.array(A1["posterior_level_bootstrap_95ci_agreement"])[:, 1] - np.array(A1["agreement_with_exact"])
ax[1].errorbar(A1["total_simulations"], A1["agreement_with_exact"], yerr=np.vstack([alo, ahi]), fmt="s-", capsize=2, color="C1")
ax[1].axhline(1, color="k", ls="--", lw=1); ax[1].set_xscale("log", base=2); ax[1].set_ylim(0, 1.05)
ax[1].set_xlabel("total simulations (6 arms)"); ax[1].set_ylabel("agreement with exact action")
fig.suptitle("EXPLORATORY / POST-HOC: synthetic-state B1 diagnostic (one-step Arena-N)", fontsize=9); fig.tight_layout()
fig.savefig(os.path.join(FIG, "fig1_budget_buys.png"), dpi=170); plt.close(fig)

fig, ax = plt.subplots(1, 2, figsize=(8, 3.2))
for flag, c, lab in [(False, "C0", "no shift"), (True, "C3", "shifted")]:
    s = d[d.shifted == flag]
    ax[0].scatter(s.pilot_crr, s[yname], s=14, c=c, label=lab, alpha=.8)
    ax[1].scatter(s.pilot_rcomp, s[yname], s=14, c=c, alpha=.8)
ax[0].set_xlabel("pilot CRR"); ax[0].set_ylabel("quality-qualified savings"); ax[0].legend(frameon=False)
ax[1].set_xlabel("pilot $R_{comp}$ (raw units)")
fig.suptitle("EXPLORATORY / POST-HOC: H5 predictors (held-out regimes)", fontsize=9); fig.tight_layout()
fig.savefig(os.path.join(FIG, "fig2_h5_predictors.png"), dpi=170); plt.close(fig)

fig, ax = plt.subplots(figsize=(4.2, 3.2))
r_ = [rmse[M] for M in Ms]
ax.loglog(Ms, r_, "o-", label="EVPI RMSE (normalized)")
ax.loglog(Ms, [r_[0] * np.sqrt(Ms[0] / M) for M in Ms], "k--", lw=1, label="$1/\\sqrt{M}$ reference")
ax.axhline(0.01, color="C3", ls=":", label="0.01 tolerance")
ax.set_xlabel("posterior samples $M$"); ax.set_ylabel("RMSE / payoff range"); ax.legend(frameon=False)
fig.suptitle("EXPLORATORY: Arena-N EVPI estimator scaling", fontsize=9); fig.tight_layout(rect=[0, 0, 1, 0.92]); fig.savefig(os.path.join(FIG, "fig3_evpi_scaling.png"), dpi=170); plt.close(fig)

# Machine-readable manuscript tables, all explicitly marked exploratory.
pd.DataFrame({
    "status": "EXPLORATORY_POST_HOC",
    "total_simulations": A1["total_simulations"],
    "mean_normalized_rcomp": A1["mean_rcomp_normalized"],
    "rcomp_ci95_low": [x[0] for x in A1["posterior_level_bootstrap_95ci_rcomp"]],
    "rcomp_ci95_high": [x[1] for x in A1["posterior_level_bootstrap_95ci_rcomp"]],
    "agreement_exact": A1["agreement_with_exact"],
    "agreement_ci95_low": [x[0] for x in A1["posterior_level_bootstrap_95ci_agreement"]],
    "agreement_ci95_high": [x[1] for x in A1["posterior_level_bootstrap_95ci_agreement"]],
}).to_csv(os.path.join(OUT, "table1_budget_buys.csv"), index=False)
pd.DataFrame([
    {"status":"EXPLORATORY_POST_HOC", "statistic":k, "estimate":v[0], "ci95_low":v[1][0], "ci95_high":v[1][1]}
    for k,v in H5.items() if isinstance(v, list) and len(v)==2 and isinstance(v[1], list)
]).to_csv(os.path.join(OUT, "table2_h5_components.csv"), index=False)
pd.DataFrame({
    "status":"EXPLORATORY_POST_HOC", "M":Ms,
    "rmse_normalized": [rmse[M] for M in Ms],
}).to_csv(os.path.join(OUT, "table3_evpi_scaling.csv"), index=False)
print(json.dumps(res, indent=1))
