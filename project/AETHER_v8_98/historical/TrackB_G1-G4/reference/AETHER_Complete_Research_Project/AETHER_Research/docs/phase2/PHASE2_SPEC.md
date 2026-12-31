# AETHER Phase 2 — Estimator specification

## 1. Scope

Phase 2 implements and tests uncertainty/finite-computation estimators in a deliberately controlled **one-step T1 benchmark**. The continuation policy is fixed to terminate after the current action. This isolates estimator mechanics from the adaptive multi-step policy solved in Phase 1.

The benchmark is not the final AETHER controller. In particular, Phase 2 does not implement information-gathering actions, THINK/PROBE/ACT, multi-agent budget allocation, or a full episode regret estimator.

## 2. Posterior model and exact conditional action values

For observed contextual counts `n[a,b]`, each independent opponent response row has posterior concentration

\[
\alpha_{a,b}^{post}=\alpha_b+n[a,b].
\]

For a sampled latent opponent model \(\theta\), the one-step action value is calculated exactly:

\[
Q_a(\theta)=\sum_{b=0}^{2}\theta_{a,b}r(a,b).
\]

The posterior mean action value is also analytic:

\[
\mathbb E[Q_a(\theta)\mid n]=\sum_b
\frac{\alpha_b+n[a,b]}{\sum_j(\alpha_j+n[a,j])}r(a,b).
\]

This isolates model uncertainty from rollout noise: posterior model samples are generated first, then finite rollouts are sampled conditional on each fixed model.

## 3. EVPI definitions and estimators

For this one-step fixed-continuation benchmark:

\[
EVPI=\mathbb E_{\theta\mid n}[\max_a Q_a(\theta)]
-\max_a\mathbb E_{\theta\mid n}[Q_a(\theta)].
\]

Implemented diagnostics:

- **Plug-in:** replace \(\theta\) by its posterior mean before maximizing. This collapses the uncertainty term and is expected to return zero in this setup; it is a baseline, not a good EVPI estimator.
- **Nested Monte Carlo:** average the per-model maximum of exact conditional Q values, then subtract the maximum analytic posterior-mean Q. This has ordinary finite-sample Monte Carlo error.
- **Two-half replication diagnostic:** estimate the expected maximum separately on each half, subtract the exact analytic posterior-mean baseline, and average. Because conditional Q and the posterior-mean baseline are exact in this one-step setting, this is algebraically identical to pooled nested Monte Carlo; it is not an independent bias correction.

The current reported EVPI reference uses 200,000 posterior draws. It is a high-sample numerical reference, **not an analytic exact integral**. Repeated 100-run diagnostics compare finite-sample estimates against that reference; this does not prove unbiasedness.

## 4. Rollout table and common random numbers

For each posterior model and rollout replicate, one uniform random number is reused across all three action-specific categorical inverse-CDF draws. The resulting reward vector is stored as one paired row. The implementation retains each model's full 3x3 sample covariance matrix; it does not replace paired outcomes with independent action samples or discard covariance.

The table contains:

- sampled latent opponent models `theta`;
- exact conditional values `true_q`;
- paired finite-rollout rewards;
- action-wise rollout means;
- per-model action-value covariance matrices.

## 5. Computational regret

The root planner selects one action from finite rollout estimates of posterior-predictive values. The computational regret is

\[
R_{comp}=\max_a \bar Q_a-\bar Q_{\hat a},
\quad \hat a=\arg\max_a\widehat{\bar Q}_a,
\]

where \(\bar Q_a=E_\theta[Q_a(\theta)]\) is calculated analytically from the Dirichlet posterior. This isolates finite-computation action-selection loss from EVPI. The rollout table's finite posterior-model sample and conditional rollouts both contribute to \(\widehat{\bar Q}_a\). The evaluator does **not** use either clairvoyant per-model regret \(\max_a Q_a(\theta)-Q_{\hat a}(\theta)\) or the invalid noisy-max proxy \(E[\max_a\widehat Q_a]-\max_a E[\widehat Q_a]\).

The default symmetric prior and cyclic payoff produce a three-way root tie, so that configuration cannot validate nonzero root-action \(R_{comp}\). The measured \(R_{comp}\) grid therefore uses an explicitly near-symmetric prior \(Dirichlet(1.1,1,1)\); the symmetric prior remains useful for the EVPI demonstration.

## 6. Approved CRR edge convention

\[
CRR_{op}=\frac{R_{comp}}{R_{comp}+\max(0,EVPI_{raw})}.
\]

The convention is shared by T1/P2 and Arena-N/P4:

- Preserve and report the raw finite-sample EVPI estimate. Because EVPI is a difference of Monte Carlo estimates, a negative sample estimate can occur even though population EVPI is non-negative.
- Clip only the operational EVPI component to zero when calculating CRR; emit `negative_finite_sample_evpi_clipped` so the raw noise remains visible.
- Computational regret is structurally non-negative. A negative value is an invalid estimator result and raises an error rather than being clipped.
- If both operational components are zero, return operational CRR=0 and emit `zero_total_regret`. This is a defined engineering fallback for an otherwise undefined mathematical 0/0 ratio, not a claim that the ratio itself is defined.
- Otherwise calculate CRR using the operational components. `crr_diagnostics` exposes raw values, operational values, CRR and status; `crr` is the scalar convenience wrapper.

This convention is an operational routing contract. Raw EVPI must remain available in experiment records and diagnostic reports.

## 7. Validation plan/results

The test suite covers posterior updates, exact conditional Q calculations, paired rollout reproducibility, covariance shape/symmetry, EVPI estimator behavior, action-selection regret, and CRR domain checks. The reproducible experiment grid varies posterior model count and rollout count. See `PHASE2_VALIDATION.md` and `PHASE2_RESULTS.json`.

## 8. Deferred work

1. Exact posterior integration of \(\mathbb E[\max_a Q_a(\theta)]\) for the selected payoff/prior family.
2. Repeated-seed comparisons across a broader posterior and payoff grid, including confidence interval coverage and estimator failure rates. The current 30-run grid is a pilot, not a power-calibrated confirmatory study.
3. Multi-step fixed-continuation rollout values and separation of root-action regret from full-episode Bayes-optimal regret.
4. Probe likelihoods conditioned on chosen action/context and comparisons to IDS/BAMCP-style baselines.
5. Full CRR controller and THINK/PROBE/ACT policy only after estimator validation.
