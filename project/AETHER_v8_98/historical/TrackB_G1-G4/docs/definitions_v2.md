# AETHER Track B — Definitions v2

**Version:** 2.0  
**Date:** 30 November 2026  
**Status:** AI-reviewed working definitions; **not independently reviewed, not expert-approved, and not preregistered**.  
**Estimand decision:** Exact Bayes-adaptive DP calibration on small instances; reference-policy-relative computational gap on large instances.

## 1. Decision setting and notation

Let \(D\) denote the complete real information state available at a decision, \(\theta^\star\) the actual but unknown environment/opponent parameter, and \(p(\theta^\star\mid D)\) the posterior. Let \(H\) be the remaining real interaction horizon and \(\Pi_H\) the common admissible class of history-dependent policies. Policies may condition on real actions, observations, and posterior updates during the episode.

Let \(J(\pi;\theta^\star,D)\) be the expected cumulative real-environment reward from executing policy \(\pi\), under the stated horizon and reward convention. This expectation includes real environment transition/outcome randomness, but not private planner simulation randomness.

Let \(Z_{1:H}\) denote the complete private computation-randomness stream used by a planner over the remaining decision horizon. It includes posterior draws, simulated trajectories, tree expansion, randomized tie-breaking, and random computation scheduling. At each real decision \(t\), the planner may replan using current real history \(D_t\) and a **fresh private random variable** \(Z_t\). Conditional on the real information available at that decision, private randomness must be generated independently of the actual hidden parameter and actual future environment noise.

Write \(\tilde\theta_t\sim p(\theta\mid D_t)\) for a hypothetical posterior draw made internally at replan \(t\). It is not the actual latent parameter \(\theta^\star\), and it is not an observation of \(\theta^\star\).

## 2. Randomized, history-dependent replanning policy

A planner that replans at every real decision does not generally return one fixed deterministic policy. It induces a **randomized, history-dependent policy**. Formally, its action at time \(t\) can be represented by a stochastic decision kernel

\[
\mu_{A,t}(a_t\mid h_t,Z_{1:t}),
\]

where \(h_t\) is the real interaction history available at time \(t\), and \(Z_{1:t}\) contains the private computation randomness used up to that replan. Equivalently, conditional on the complete private random stream \(Z_{1:H}\), the planner induces a history-dependent policy \(\pi_A(D,Z_{1:H};C)\in\Pi_H\).

The policy value must average over **fresh computation randomness at every replan**, not just one root search or one lucky tree:

\[
V_A(D;C)=
\mathbb E_{Z_{1:H}\mid D,C}
\mathbb E_{\theta^\star\mid D}
\left[
J\!\left(\pi_A(D,Z_{1:H};C);\theta^\star,D\right)
\right].
\]

The real trajectory's observations update the real information state and can affect later replans. Private simulated observations stay private; they must not be inserted into the real history as if they had been observed in the environment.

The required non-leakage condition is that the complete private computation stream is generated from \(D\), the declared computation budget, and private random seeds, without reading \(\theta^\star\) or sharing actual hidden environment random numbers:

\[
Z_{1:H}\perp\!\!\!\perp \theta^\star\mid D
\]

at the initial decision, with the corresponding conditional independence at each later replan given the real history then available. This condition must be tested at the simulator/wrapper boundary. Common-random-number coupling is permitted only if it preserves each method's marginal law and does not expose actual hidden variables to private planning.

## 3. Bayes-adaptive and perfect-information values

The Bayes-adaptive value is

\[
V_{\mathrm{BA}}(D)=
\sup_{\pi\in\Pi_H}
\mathbb E_{\theta^\star\sim p(\theta\mid D)}
[J(\pi;\theta^\star,D)].
\]

The policy may learn from real within-episode observations. The policy class and reward/horizon convention must match those used to evaluate the tested planner.

The perfect-information value is

\[
V_{\mathrm{PI}}(D)=
\mathbb E_{\theta^\star\sim p(\theta\mid D)}
\left[\sup_{\pi\in\Pi_H}J(\pi;\theta^\star,D)\right].
\]

The informed policy may condition on \(\theta^\star\) from the start, but receives no other advantage. Define

\[
EVPI(D)=V_{\mathrm{PI}}(D)-V_{\mathrm{BA}}(D)\geq 0.
\]

## 4. Computational value and decomposition

For planner \(A\) under declared budget/cost \(C\), define

\[
R_{\mathrm{comp}}(D;A,C)=V_{\mathrm{BA}}(D)-V_A(D;C),
\]

and

\[
R_{\mathrm{total}}(D;A,C)=V_{\mathrm{PI}}(D)-V_A(D;C).
\]

Provided the returned randomized policy is admissible in the same \(\Pi_H\), and all expectations include real environment randomness, posterior uncertainty, and fresh private computation randomness at every replan,

\[
\boxed{R_{\mathrm{total}}=EVPI+R_{\mathrm{comp}}.}
\]

This is an add-and-subtract identity, not a novelty claim. \(R_{\mathrm{comp}}\geq0\) follows when \(V_{\mathrm{BA}}\) is the supremum over the same policy class and the planner's policy is feasible.

## 5. Exact-oracle and large-instance reference convention

**Small calibration instances:** use exact Bayes-adaptive dynamic programming for \(V_{\mathrm{BA}}\) and exact or certified per-\(\theta^\star\) optimization for \(V_{\mathrm{PI}}\), under the same policy class, reward, and horizon. These cases calibrate estimators and test numerical closure.

**Large instances:** use an independently evaluated high-budget feasible reference policy, denoted \(V_{\mathrm{BA,ref}}\), and report

\[
R_{\mathrm{comp,ref}}=V_{\mathrm{BA,ref}}-V_A,
\qquad
EVPI_{\mathrm{ref}}=V_{\mathrm{PI,ref}}-V_{\mathrm{BA,ref}}.
\]

Unless the reference supplies a valid certificate/bound, these are **reference-relative quantities**, not exact regret components. If the feasible reference underestimates the true Bayes-adaptive optimum, define

\[
\Delta_{\mathrm{ref}}=V_{\mathrm{BA}}-V_{\mathrm{BA,ref}}\geq0.
\]

Then, assuming the per-\(\theta\) perfect-information reference is exact for this illustration,

\[
EVPI_{\mathrm{ref}}=EVPI+\Delta_{\mathrm{ref}},
\qquad
R_{\mathrm{comp,ref}}=R_{\mathrm{comp}}-\Delta_{\mathrm{ref}},
\]

and therefore

\[
EVPI_{\mathrm{ref}}+R_{\mathrm{comp,ref}}
=EVPI+R_{\mathrm{comp}}
=R_{\mathrm{total}}.
\]

Thus, an undershooting Bayes-adaptive reference **moves mass from the computational component into the information component**: EVPI is inflated and \(R_{\mathrm{comp}}\) is deflated by the same residual reference gap. The total can remain correct while the split is misleading. If \(R_{\mathrm{comp}}<\Delta_{\mathrm{ref}}\), the reference-relative computational gap can even become negative; do not silently clip it.

If \(V_{\mathrm{PI,ref}}\) is also approximate, its own error further affects EVPI and the total reference-relative quantity. Report both reference ladders and their uncertainty separately.

Calibration ladder:
1. Compare the reference planner against exact DP on the largest small instances where exact DP is feasible.
2. Increase Bayes-adaptive and per-\(\theta\) reference budgets over a predeclared development-only ladder.
3. Independently evaluate selected policies on held-out evaluation randomness.
4. Measure error and split sensitivity for \(V_{\mathrm{BA,ref}}\), \(V_{\mathrm{PI,ref}}\), \(EVPI_{\mathrm{ref}}\), and \(R_{\mathrm{comp,ref}}\), not only their sum.
5. Report the residual reference gap on exact instances and how it shifts the component split. Do not claim a certified error bound without a certificate.

## 6. Estimation protocol

For each real information state \(D\), integrate over posterior samples, independently run the exact oracle or reference planner, run the finite-computation planner with fresh private randomness at each replan, and evaluate the resulting policy on independent real-environment evaluation randomness. Average over posterior integration, computation randomness, and real interaction randomness. Record all seeds and traces. Use only development data to choose sample sizes, variance reduction, tolerances, and stopping precision.

## 7. CRR convention

CRR remains a descriptive secondary diagnostic:

\[
CRR=\frac{R_{\mathrm{comp}}}{R_{\mathrm{comp}}+EVPI}.
\]

If the denominator is zero, record `NA` with status `zero_total_regret`. Do not silently clip negative estimates. Report \(R_{\mathrm{comp}}\) and EVPI separately. CRR is not a stopping or allocation signal.

## 8. Stopping, allocation, and cost

Drive stopping/allocation using expected marginal reduction in \(R_{\mathrm{comp}}\) per unit of declared cost. EVPI is a separate information-uncertainty diagnostic, not a quantity that computation necessarily reduces. Use coherent units (reward/simulation or reward/end-to-end second) and report planning, allocation, environment, logging, wall-clock, memory, and deadline costs separately.

## 9. Scope and limitations

The decomposition requires identical horizon, reward, state/information, and admissible policy class across values; the informed policy receives only the information advantage; the Bayes-adaptive policy can use all real observations; planner output is admissible; private computation randomness is independent of actual hidden parameters conditional on real information; and all expectations are averaged as defined. If any condition fails, revise the estimand before experiments.
