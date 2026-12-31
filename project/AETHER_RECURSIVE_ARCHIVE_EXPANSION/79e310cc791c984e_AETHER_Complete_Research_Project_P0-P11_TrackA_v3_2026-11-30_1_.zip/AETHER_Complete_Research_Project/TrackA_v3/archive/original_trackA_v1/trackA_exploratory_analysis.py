#!/usr/bin/env python3
"""Track A exploratory analyses (NOT preregistered, NOT P9 test seeds).

Usage:  REPO=/path/to/AETHER_Research python trackA_exploratory_analysis.py
Needs:  numpy scipy pandas matplotlib, and the AETHER repo on PYTHONPATH (src/).
All randomness is seeded. Outputs: trackA_results.json, fig1/fig2/fig3 PNG files.
"""
import json, os, sys
import numpy as np, pandas as pd
from scipy.stats import spearmanr, kendalltau, rankdata
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

REPO = os.environ.get("REPO", ".")
OUT = os.environ.get("OUT", ".")
sys.path.insert(0, os.path.join(REPO, "src"))
from triage.envs.arena_n import PAYOFF
from triage.models.dirichlet_model import DirichletOpponentModel
from triage.planners.triage_policy import estimate_decomposition

P = np.asarray(PAYOFF, float)
RANGE = float(P.max() - P.min())          # 7.0
res = {"payoff_range": RANGE, "seeds": {"posteriors": 20261129, "rollouts": 7, "h1": 99}}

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
      "exact_greedy_total_regret_normalized": None, "n_posteriors": len(post)}
evpis = []
for i, m in enumerate(post):
    d = estimate_decomposition(m, n_models=2048, rollout_count=8, seed=1000 + i, n_rollout_replicates=8)
    evpis.append(d.raw_evpi)
evpis = np.asarray(evpis)
for b in budgets:
    r, ag = zip(*[rollout_stats(m.mean(), b, 400, rng) for m in post])
    A1["mean_rcomp_normalized"].append(float(np.mean(r) / RANGE))
    A1["agreement_with_exact"].append(float(np.mean(ag)))
A1["mean_evpi_normalized"] = float(evpis.mean() / RANGE)
A1["exact_greedy_total_regret_normalized"] = A1["mean_evpi_normalized"]   # identity: exact greedy has R_comp = 0
# cross-check against the repository's own estimator (should agree within Monte Carlo error)
chk_mine, chk_repo = [], []
for i, m in enumerate(post[:40]):
    chk_mine.append(rollout_stats(m.mean(), 16, 2000, np.random.default_rng(500 + i))[0])
    chk_repo.append(estimate_decomposition(m, n_models=256, rollout_count=16, seed=2000 + i,
                                           n_rollout_replicates=2000).computational_regret)
A1["crosscheck_rcomp_per_arm16_mine_vs_repo"] = {
    "mine_mean": float(np.mean(chk_mine)), "repo_mean": float(np.mean(chk_repo)),
    "max_abs_diff_over_40_posteriors": float(np.max(np.abs(np.array(chk_mine) - np.array(chk_repo))))}
res["analysis1_budget_buys"] = A1

# --------------------------------------------- Analysis 2: EVPI scaling with M
rng = np.random.default_rng(res["seeds"]["h1"])
Ms = [4, 8, 16, 32, 64, 128, 256, 512, 1024]
npost, REF, REPS = 40, 400_000, 300
qmat_ref_se = []
sq = {M: [] for M in Ms}
for m in make_posteriors(npost, 424242):
    qbar = np.einsum("ij,ij->i", m.mean(), P)
    def evpi_from(n):
        th = m.sample(n, rng)                          # (n,6,5)
        return float(np.einsum("nij,ij->ni", th, P).max(axis=1).mean() - qbar.max())
    chunks = [np.einsum("nij,ij->ni", m.sample(100_000, rng), P).max(axis=1) for _ in range(REF // 100_000)]
    allmax = np.concatenate(chunks)
    ref = float(allmax.mean() - qbar.max()); qmat_ref_se.append(float(allmax.std(ddof=1) / np.sqrt(len(allmax))))
    for M in Ms:
        ests = np.array([evpi_from(M) for _ in range(REPS)])
        sq[M].append(float(np.mean((ests - ref) ** 2)))
rmse = {M: float(np.sqrt(np.mean(sq[M])) / RANGE) for M in Ms}
slope = float(np.polyfit(np.log(Ms), np.log([rmse[M] for M in Ms]), 1)[0])
res["analysis2_evpi_scaling"] = {
    "M": Ms, "rmse_normalized_by_payoff_range": [rmse[M] for M in Ms], "loglog_slope": slope,
    "reference_draws": REF, "max_reference_se_raw": float(max(qmat_ref_se)), "n_posteriors": npost,
    "replicates_per_M_per_posterior": REPS,
    "extrapolated_M_for_rmse_0.01": float(64 * (rmse[64] / 0.01) ** 2),
    "note": "Arena-N one-step setting; normalized by Arena payoff range (7.0). Not directly comparable with E1 (T1 payoff range)."}

# --------------------------------------------------- Analysis 3: H5 re-analysis
d = pd.read_csv(os.path.join(REPO, "results/phase10/H5_HELDOUT_PHASE_DIAGRAM.csv"))
y = "mean_quality_qualified_savings_fraction"
def boot(stat, n=4000, seed=5):
    r = np.random.default_rng(seed); out = []
    for _ in range(n):
        i = r.integers(0, len(d), len(d)); out.append(stat(d.iloc[i]))
    return [float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))]
def sp(a, b): return lambda x: spearmanr(x[a], x[b])[0]
def partial(a, b, c):
    def f(x):
        R = lambda s: rankdata(x[s])
        Z = np.column_stack([np.ones(len(x)), R(c)])
        ra = R(a) - Z @ np.linalg.lstsq(Z, R(a), rcond=None)[0]
        rb = R(b) - Z @ np.linalg.lstsq(Z, R(b), rcond=None)[0]
        return float(np.corrcoef(ra, rb)[0, 1])
    return f
d["one_minus_crr"] = 1 - d.pilot_crr
H5 = {"n_regimes": int(len(d)),
      "spearman_crr_vs_savings": [float(spearmanr(d.pilot_crr, d[y])[0]), boot(sp("pilot_crr", y))],
      "spearman_1minus_crr_vs_savings": [float(spearmanr(d.one_minus_crr, d[y])[0]), boot(sp("one_minus_crr", y))],
      "kendall_tau_1minus_crr_vs_savings": float(kendalltau(d.one_minus_crr, d[y])[0]),
      "spearman_rcomp_vs_savings": [float(spearmanr(d.pilot_rcomp, d[y])[0]), boot(sp("pilot_rcomp", y))],
      "spearman_evpi_vs_savings": [float(spearmanr(d.pilot_evpi, d[y])[0]), boot(sp("pilot_evpi", y))],
      "spearman_evpi_vs_rcomp": float(spearmanr(d.pilot_evpi, d.pilot_rcomp)[0]),
      "partial_rank_rcomp_given_evpi": [partial("pilot_rcomp", y, "pilot_evpi")(d), boot(partial("pilot_rcomp", y, "pilot_evpi"))],
      "partial_rank_evpi_given_rcomp": [partial("pilot_evpi", y, "pilot_rcomp")(d), boot(partial("pilot_evpi", y, "pilot_rcomp"))],
      "frac_crr_exactly_0": float((d.pilot_crr == 0).mean()), "frac_crr_exactly_1": float((d.pilot_crr == 1).mean()),
      "mean_qq_savings_shifted": float(d[d.shifted][y].mean()), "mean_qq_savings_not_shifted": float(d[~d.shifted][y].mean()),
      "spearman_shifted_flag_vs_savings": float(spearmanr(d.shifted.astype(int), d[y])[0]),
      "note": "Post-hoc, exploratory. Rank-based partial correlations via rank residuals; bootstrap resamples regimes (4000)."}
res["analysis3_h5_reanalysis"] = H5

json.dump(res, open(os.path.join(OUT, "trackA_results.json"), "w"), indent=1)

# ------------------------------------------------------------------ figures
plt.rcParams.update({"font.size": 9})
fig, ax = plt.subplots(1, 2, figsize=(8, 3.2))
ax[0].plot(A1["total_simulations"], A1["mean_rcomp_normalized"], "o-", label="rollout-greedy $R_{comp}$")
ax[0].axhline(0, color="k", ls="--", lw=1, label="exact greedy (0 simulations)")
ax[0].set_xscale("log", base=2); ax[0].set_xlabel("total simulations (6 arms)"); ax[0].set_ylabel("normalized $R_{comp}$"); ax[0].legend(frameon=False)
ax[1].plot(A1["total_simulations"], A1["agreement_with_exact"], "s-", color="C1")
ax[1].axhline(1, color="k", ls="--", lw=1); ax[1].set_xscale("log", base=2); ax[1].set_ylim(0, 1.05)
ax[1].set_xlabel("total simulations (6 arms)"); ax[1].set_ylabel("agreement with exact action")
fig.suptitle("Exploratory: what the simulation budget buys (one-step Arena-N)", fontsize=9); fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig1_budget_buys.png"), dpi=170); plt.close(fig)

fig, ax = plt.subplots(1, 2, figsize=(8, 3.2))
for flag, c, lab in [(False, "C0", "no shift"), (True, "C3", "shifted")]:
    s = d[d.shifted == flag]
    ax[0].scatter(s.pilot_crr, s[y], s=14, c=c, label=lab, alpha=.8)
    ax[1].scatter(s.pilot_rcomp, s[y], s=14, c=c, alpha=.8)
ax[0].set_xlabel("pilot CRR"); ax[0].set_ylabel("quality-qualified savings"); ax[0].legend(frameon=False)
ax[1].set_xlabel("pilot $R_{comp}$ (raw units)")
fig.suptitle("Held-out regimes (n=120): CRR vs $R_{comp}$ as predictors of savings", fontsize=9); fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig2_h5_predictors.png"), dpi=170); plt.close(fig)

fig, ax = plt.subplots(figsize=(4.2, 3.2))
r_ = [rmse[M] for M in Ms]
ax.loglog(Ms, r_, "o-", label="EVPI RMSE (normalized)")
ax.loglog(Ms, [r_[0] * np.sqrt(Ms[0] / M) for M in Ms], "k--", lw=1, label="$1/\\sqrt{M}$ reference")
ax.axhline(0.01, color="C3", ls=":", label="0.01 tolerance")
ax.set_xlabel("posterior samples $M$"); ax.set_ylabel("RMSE / payoff range"); ax.legend(frameon=False)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig3_evpi_scaling.png"), dpi=170); plt.close(fig)
print(json.dumps(res, indent=1))
