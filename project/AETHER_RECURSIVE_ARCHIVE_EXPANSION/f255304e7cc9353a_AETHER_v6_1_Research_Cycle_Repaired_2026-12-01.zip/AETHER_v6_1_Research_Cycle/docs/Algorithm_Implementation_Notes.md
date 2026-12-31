# AETHER v6 — Algorithm implementation notes

## Canonical BMPS task

The v6 `bmps.py` implements both the single-parameter Beta-Bernoulli prediction problem and the multi-option Beta-Bernoulli metalevel probability model from Callaway et al. In the one-parameter case, the paper notes that VPI-sub equals VPI, so the duplicate feature is collapsed. In the multi-option task, VPI-sub is computed for the subset parameter relevant to each computation. The approximate computation value is

\[
\widehat{VOC}(b;w)=w_1 VOI_1(b)+(1-w_1)VPI(b)-w_4 c,
\quad 0\leq w_1\leq1,\quad 1\leq w_4\leq h.
\]

For the multi-option problem the full score is \(w_1 VOI_1(c_i,b)+w_2 VPI(b)+w_3 VPI_{sub}(c_i,b)-w_4 cost(c_i)\), with \(w_1+w_2+w_3=1\), \(w_j\in[0,1]\), and \(w_4\in[1,h]\). Weights are selected by Gaussian-process Bayesian optimization with expected improvement on development episodes, respecting the published simplex and cost-weight constraints. The multi-option task also includes exact metalevel DP, meta-greedy, blinkered, and full-deliberation reference policies. This is a task-faithful canonical metalevel implementation, not yet a full BMPS implementation for Arena-Deep or emergency-management allocation. Current development results do not establish performance parity.

## IDS and variance-based IDS

For each arm \(a\), posterior Monte Carlo estimates

\[
\Delta(a)=\mathbb E[\max_j\theta_j]-\mathbb E[\theta_a],\qquad
 g(a)=I(A^*;Y_a).
\]

IDS selects an action distribution minimizing

\[
\frac{(p^\top\Delta)^2}{p^\top g}.
\]

The finite-action optimizer is searched over pure actions and pairwise mixtures (the standard two-action-support reduction). V-IDS replaces mutual information with

\[
v(a)=\operatorname{Var}(\mathbb E[Y_a\mid A^*]),
\quad \min_p\frac{(p^\top\Delta)^2}{p^\top v}.
\]

The current v6 implementation uses posterior Monte Carlo to estimate \(\Delta,g,v\) for independent Beta-Bernoulli arms. This approximation and its Monte Carlo error must be recorded. It is not a substitute for the correlated-arm implementations in the full Russo–Van Roy experiments.

## Knowledge Gradient

For independent Beta-Bernoulli arms, v6 computes exact one-step KG for each arm:

\[
KG(a)=\mathbb E_Y\left[\max_j\mathbb E[\theta_j\mid Y,a]\right]
-\max_j\mathbb E[\theta_j].
\]

Predictive outcomes are Bernoulli with probability \(\alpha_a/(\alpha_a+\beta_a)\); both posterior updates are evaluated exactly. This is the canonical one-step KG criterion for this finite conjugate problem.

## Static and Dynamic VOC

For a deterministic root-to-leaf tree, the leaf action values have a Gaussian posterior and computations return Gaussian-noisy samples. Static values back up posterior means before maximizing; dynamic values take the posterior expectation of the maximum over leaf values. A candidate computation's VOC is the expected increase in the maximum root action value after observing the computation outcome. The v6 implementation uses Monte Carlo integration for the dynamic expected maxima and for the one-step expected VOC. It must report the Monte Carlo sample count and integration uncertainty. It does not claim to reproduce every experiment or stochastic-transition extension in Sezener & Dayan.

## BAMCP candidate

The independent v6 `bamcp.py` implementation samples one posterior model at the root of each simulation, holds it fixed for the full simulated trajectory, uses UCT over Bayes-adaptive information states, and completes new branches with a posterior-mean greedy rollout. The planner API receives public posterior counts and state but not the true environment parameter. It matches the exact-DP root action on a tiny horizon-3 calibration case at 5,000 simulations; broader calibration and hyperparameter parity remain outstanding.
