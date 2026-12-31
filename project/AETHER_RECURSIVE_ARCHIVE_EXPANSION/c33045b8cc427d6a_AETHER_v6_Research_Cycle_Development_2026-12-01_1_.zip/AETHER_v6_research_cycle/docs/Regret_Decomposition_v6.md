# AETHER v6 — Regret Decomposition for Sequential Bayesian Planning

**Status:** mathematical specification for development and external review; not yet independently human-reviewed.  
**Scope:** finite-horizon Bayesian sequential decision problems with bounded rewards.  
**Version rule:** this note supersedes earlier informal formulations for new v6 work only. It does not alter P0–P11, Track A, or Track B v4/v5 estimands or outcomes.

## 1. Decision problem

Let \(\theta\in\Theta\) be an unknown, episode-persistent environment parameter with current posterior belief \(b(\theta)=p(\theta\mid h_0)\), where \(h_0\) is the information available at the decision point. A policy \(\pi\in\Pi\) maps observable histories to admissible actions. The policy may be randomized. For a fixed \(\theta\), define its value

\[
V^\pi(\theta;h_0)=\mathbb E\!\left[\sum_{t=0}^{H-1}\gamma^t r_t\mid \theta,h_0,\pi\right],
\]

where the expectation is over environment transitions, observations, and any policy randomization. The policy class \(\Pi\), horizon, discounting, action constraints, observation model, and reward function are held fixed in every term below.

The Bayes-adaptive value is

\[
V_{BA}(b,h_0)=\sup_{\pi\in\Pi_{BA}}\mathbb E_{\theta\sim b}[V^\pi(\theta;h_0)],
\]

where \(\Pi_{BA}\) contains policies that may condition on observations as they arrive but do not observe the latent \(\theta\) directly. The perfect-information value is

\[
V_{PI}(b,h_0)=\mathbb E_{\theta\sim b}\left[\sup_{\pi\in\Pi_{PI}(\theta)}V^\pi(\theta;h_0)\right],
\]

where \(\Pi_{PI}(\theta)\) has the same physical actions, horizon, rewards, and observation opportunities as \(\Pi_{BA}\), but the policy is additionally given \(\theta\). Thus EVPI does not grant extra sensors, extra time, or a different environment; it grants only knowledge of the latent parameter.

A computational procedure with budget \(c\) returns a possibly randomized executable policy \(\widehat\pi_c\). Its internal random seed \(\omega\) is independent of the true environment parameter conditional on \(h_0\). The policy may use posterior samples, search trees, rollouts, and observed histories; all such internal randomization is included in \(\omega\). The policy is evaluated in the true environment, not in the sampled model used internally during planning.

## 2. Definitions

\[
\mathrm{EVPI}(b,h_0)=V_{PI}(b,h_0)-V_{BA}(b,h_0)\geq 0.
\]

\[
R_{comp}(\widehat\pi_c;b,h_0)=V_{BA}(b,h_0)-\mathbb E_{\omega}\mathbb E_{\theta\sim b}
  [V^{\widehat\pi_c(\omega)}(\theta;h_0)].
\]

\[
R_{total}(\widehat\pi_c;b,h_0)=V_{PI}(b,h_0)-\mathbb E_{\omega,\theta}
  [V^{\widehat\pi_c(\omega)}(\theta;h_0)].
\]

Here \(R_{comp}\) is reference-relative to the Bayes-optimal policy value. It includes approximation error, finite computation, search-policy randomness, and any deliberate early stopping. It is not necessarily reducible by simply increasing simulation count if the algorithm has structural bias.

## 3. Decomposition theorem

**Theorem.** If (i) \(V_{PI}\) and \(V_{BA}\) are defined over the same problem and compatible policy classes above; (ii) \(\widehat\pi_c\) is admissible for \(\Pi_{BA}\); (iii) the algorithm's internal randomization is independent of the true \(\theta\) conditional on \(h_0\); and (iv) all expectations exist, then

\[
\boxed{R_{total}=\mathrm{EVPI}+R_{comp}.}
\]

**Proof.** Add and subtract \(V_{BA}(b,h_0)\):

\[
\begin{aligned}
R_{total}
&=V_{PI}-\mathbb E_{\omega,\theta}[V^{\widehat\pi_c(\omega)}(\theta)]\\
&=(V_{PI}-V_{BA})+\left(V_{BA}-\mathbb E_{\omega,\theta}[V^{\widehat\pi_c(\omega)}(\theta)]\right)\\
&=\mathrm{EVPI}+R_{comp}.
\end{aligned}
\]
\(\square\)

The identity itself is algebraic. The substantive assumptions are what make the terms meaningful and comparable: the same policy/observation constraints, a genuine latent-parameter oracle, an admissible policy, and no leakage of the true latent parameter into the computation procedure.

## 4. Posterior sampling and independence

A posterior draw \(\widetilde\theta\sim b(\cdot\mid h_0)\) used internally by a planner is **not** the true \(\theta\). If it is generated from an independent random stream, then conditional on \(h_0\), \(\widetilde\theta\perp\theta\), and the returned policy remains randomized but eligible for the decomposition. The same applies to independent rollout seeds and MCTS tie-breaking.

The decomposition is not valid for the intended estimand if the planner receives the simulator's hidden true \(\theta\), if a test harness reuses the true-world random draw as the planner's posterior draw, or if evaluation scores the policy inside its sampled model rather than in an independently sampled true world. These are information-leakage or estimand-substitution errors, not harmless implementation details.

For replanning, let \(\omega_t\) denote fresh internal randomness at each decision. The complete returned policy is a history-dependent randomized policy \(\widehat\pi_c(\omega_{0:H-1})\). The expectation in \(R_{comp}\) must average over the joint distribution of all fresh internal random streams, not condition on a lucky seed or on a single posterior draw.

## 5. Finite-sample estimators and reference error

On tractable instances, compute \(V_{BA}\) and \(V_{PI}\) exactly by dynamic programming and validate Monte Carlo estimators against those values.

On larger instances, if exact values are unavailable, a high-budget planner gives only a **reference-relative** quantity:

\[
\widetilde R_{comp}=\widetilde V_{BA}-\widehat V(\widehat\pi_c),\qquad
\widetilde{\mathrm{EVPI}}=\widetilde V_{PI}-\widetilde V_{BA}.
\]

These are not identified as true regret components unless reference errors are bounded. If \(|\widetilde V_{BA}-V_{BA}|\leq\epsilon_{BA}\), \(|\widetilde V_{PI}-V_{PI}|\leq\epsilon_{PI}\), and \(|\widehat V(\widehat\pi_c)-V(\widehat\pi_c)|\leq\epsilon_\pi\), then

\[
|\widetilde{\mathrm{EVPI}}-\mathrm{EVPI}|\leq\epsilon_{PI}+\epsilon_{BA},\quad
|\widetilde R_{comp}-R_{comp}|\leq\epsilon_{BA}+\epsilon_\pi.
\]

The total-regret estimate has error at most \(\epsilon_{PI}+\epsilon_\pi\). A decomposition may therefore close algebraically while the allocation of error between EVPI and computation regret is wrong. Reports must show the calibration ladder and component sensitivity to reference budget, not just the closure residual.

## 6. Operational edge cases

- Both components are non-negative in the population when the optimizations are exact and the approximate policy is admissible. Negative sample estimates are sampling/reference diagnostics; do not silently clip them in inferential analyses.
- The historical CRR, \(R_{comp}/(R_{comp}+EVPI)\), is secondary only. It is undefined when the denominator is zero; report NA, not zero or one. It is not an allocation objective in v6.
- A zero-cost exact calculation is not assumed. Count CPU and wall-clock cost for all methods, including dynamic programming and posterior integration.
- If policies are constrained differently, or one method receives extra observations, the resulting difference is not pure computational regret.
- If the planner's internal computation changes the policy class (e.g., it can query an oracle or inspect hidden state), it is not a like-for-like \(R_{comp}\) comparison.

## 7. What this theorem does not establish

The decomposition is an accounting identity under stated assumptions. It does not prove that estimating the two components is statistically easy, that either component predicts the best computation, that AETHER's stopping/allocation rule is optimal, or that it beats BMPS, Dynamic VOC, IDS/V-IDS, KG, or BAMCP. Those are separate empirical hypotheses.

## 8. Required independent review

This is an AI-assisted mathematical specification, not expert sign-off. Before submission, a human expert in Bayesian decision theory / metareasoning should review: policy-class compatibility, the oracle information structure, posterior-sampling independence, reference error bounds, and the proposed sequential estimands. Reviewer identity and comments must be recorded by the authors.
