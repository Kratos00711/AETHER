# AETHER Track B — G0-AI Adversarial Review

**Date:** 30 November 2026  
**Review status:** **AI-only review, not independent human review.** This is not expert sign-off and does not satisfy an independent human validation requirement.  
**Scope:** B0 Definitions Note v1, Section 11 checklist, plus the two mandatory corrections in the Track B Master Execution Prompt.  
**Decision:** G0-AI work product completed. Human review remains desirable; no Track B experiment or confirmatory seed has been run.

## Mandatory corrections applied

### A. Replanning makes the returned policy randomized and history-dependent

**Issue in v1:** The notation \(\pi_A(D,Z;C)\) could be read as one root-level randomized output. The planned agent replans at every real decision, drawing fresh posterior samples and using new simulation/tree randomness. A single root random variable does not adequately describe the resulting policy.

**Correction in definitions_v2.md:** The policy is represented as a stochastic history-dependent decision kernel \(\mu_{A,t}(a_t\mid h_t,Z_{1:t})\), or equivalently as a history-dependent policy conditional on the complete private random stream \(Z_{1:H}\). The value \(V_A\) explicitly averages over fresh private computation randomness at every replan, posterior uncertainty, and real environment randomness. Real observations update the real history; private simulated observations remain private.

**Adversarial qualification:** Conditional independence must be checked at each replan given the real history. A simulator that exposes the actual latent parameter, shares actual environment random numbers with private search, or writes private simulated observations into real history invalidates the stated condition. A CRN implementation needs a documented coupling proof/test showing that marginals are preserved and no hidden-state leakage occurs.

### B. Reference-planner error moves mass between components

**Issue in v1:** It stated that reference-based \(R_{\mathrm{comp,ref}}\) can understate true computational regret, but did not explicitly state the paired effect on EVPI or explain that the total may remain unchanged while the split is biased.

**Correction in definitions_v2.md:** With \(\Delta_{\mathrm{ref}}=V_{\mathrm{BA}}-V_{\mathrm{BA,ref}}\geq0\), and an exact per-\(\theta\) PI value for the derivation:
- \(EVPI_{\mathrm{ref}}=EVPI+\Delta_{\mathrm{ref}}\): EVPI is inflated.
- \(R_{\mathrm{comp,ref}}=R_{\mathrm{comp}}-\Delta_{\mathrm{ref}}\): computational regret is deflated.
- The two errors cancel in the sum, so total regret can appear stable while the split is misleading.
- If \(\Delta_{\mathrm{ref}}>R_{\mathrm{comp}}\), the reference-relative computational gap can be negative; it must not be silently clipped.
- If the PI reference is also approximate, its error additionally affects EVPI and total reference-relative regret.

The calibration ladder is expanded to measure convergence and sensitivity of both components and the residual split error, not only decomposition closure.

## Section 11 checklist — adversarial answers

### 1. Is \(\Pi_H\) defined consistently for perfect-information and Bayes-adaptive policies?

**Conditionally yes, but the policy information sets must be explicit.** Both values use the same horizon, action/observation interface, reward, admissible history-dependent policy structure, and real transition model. The PI policy is allowed to condition on \(\theta^\star\) from the start; the BA policy is not, but can use all real observations. No other privileged information or extra action capacity may differ. The definitions note makes this explicit. A human reviewer should still check whether the concrete Arena-Deep observation/action API satisfies it.

### 2. Does the Bayes-adaptive policy class include all real within-episode learning available to the agent?

**Yes by definition, not yet demonstrated by implementation.** \(\Pi_H\) permits policies to condition on real observations and posterior updates throughout the episode. The simulator and exact DP must expose the same observations and update rules. If the testbed hides observations from one policy class or gives the PI policy extra state beyond \(\theta^\star\), the comparison is invalid.

### 3. Is the separation between \(\theta^\star\) and \(\tilde\theta\) correct for root-posterior-sampling?

**Conceptually yes.** \(\theta^\star\) is the actual latent environment parameter; \(\tilde\theta_t\) is an internal posterior draw. They are not the same random variable. The planner may use \(\tilde\theta_t\) to select actions, but may not read \(\theta^\star\). The full random stream over all replans is included in \(Z_{1:H}\).

### 4. Is \(Z\perp\theta^\star\mid D\) guaranteed by the simulator and random-number architecture?

**Not yet established. This is an implementation gate.** The mathematical condition is clear, but code-level guarantees require inspection and tests of simulator construction, wrappers, seed handling, common-random-number coupling, and hidden-state access. Required tests: vary \(\theta^\star\) while holding \(D\) and private seeds fixed and verify that private planner traces are unchanged in distribution; assert planner APIs receive no true-parameter handle; separate environment and planner RNG streams; test that simulated outcomes never enter real history.

### 5. Are the EVPI and \(R_{\mathrm{comp}}\) estimands scientifically meaningful for the intended question?

**Meaningful for a bounded question.** They distinguish uncertainty that perfect information would remove from loss due to a finite-computation randomized policy, under a common Bayes-adaptive policy class. The decomposition is an identity, not a novel result. The operational value depends on accurate estimators and references. Large-instance values must be called reference-relative unless certified.

### 6. Is the reference-based large-instance convention defensible, and what bounds or sensitivity analysis are required?

**Defensible as an operational proxy, not as exact regret.** A feasible high-budget policy provides a lower bound on the optimal BA value only when independently evaluated without bias and is admissible. Its shortfall shifts mass from \(R_{\mathrm{comp}}\) into EVPI as shown in v2. Required: exact-DP calibration on small cases; a frozen reference-budget ladder; independent policy evaluation; convergence plots; component-wise split sensitivity; uncertainty intervals; and explicit disclosure that no certified bound exists unless one is proved.

### 7. Are the regret signs/non-negativity claims valid?

**Under the stated common-policy-class assumptions, yes for exact values.** \(EVPI\geq0\) because the informed policy can ignore \(\theta^\star\). \(R_{\mathrm{comp}}\geq0\) because \(V_{\mathrm{BA}}\) is a supremum over the same class and the planner's output is admissible. Estimated components can be negative from sampling/reference error; do not clip them. \(R_{\mathrm{comp,ref}}\) can also be negative if the reference gap is large.

### 8. Is the cost-aware stopping criterion dimensionally and decision-theoretically coherent?

**Potentially, with an explicit cost price and consistent units.** Expected reduction in \(R_{\mathrm{comp}}\) divided by simulation count has units reward/simulation; divided by end-to-end time has units reward/second. The threshold must use the same units and a declared opportunity-cost interpretation. Simulation and wall-clock objectives must not be mixed without a conversion or multi-objective report. Myopic marginal value may miss delayed value from computations whose benefit appears only after later replans; this is an empirical limitation to test, not assume away.

### 9. Are there counterexamples where the decomposition is algebraically valid but misleading as an allocation signal?

**Yes.**
- An agent can have high EVPI but little reducible \(R_{\mathrm{comp}}\); more computation may not help.
- A reference planner can be weak for one agent and shift component mass, distorting allocation priorities.
- A myopic marginal \(R_{\mathrm{comp}}\) estimate can undervalue computations that improve later decisions or posterior learning.
- Heterogeneous reward scales can make raw marginal reward reductions unfair unless utility normalization or stakes are explicitly part of the objective.
- A minimum-share floor can improve fairness while reducing aggregate reward; report both.
- Noisy component estimates can cause unstable lazy-heap priorities; quantify estimator uncertainty and re-ranking frequency.
- A policy selected on the same trajectories used to evaluate it can appear too strong due to selection bias; use independent evaluation randomness.
- If planner private randomness leaks actual hidden \(\theta^\star\), the decomposition's independence premise fails.

### 10. What exact changes are required before G0 can be signed off?

This AI review cannot sign off G0. A qualified human reviewer should:
1. Review definitions_v2.md and this adversarial review.
2. Inspect the actual Arena-Deep simulator, exact DP, posterior sampler, replan loop, and RNG/CRN architecture.
3. Confirm policy-class equivalence and no hidden-parameter leakage.
4. Review the reference-error decomposition and calibration plan.
5. Approve or amend the estimands and cost model in writing.
6. Record reviewer identity/qualification, date, comments, required revisions, and explicit sign-off.

## Additional pre-experiment blockers and recommendations

- The exact T1 DP is a candidate small-instance oracle, but its state/action/observation semantics must match Arena-Deep before reuse.
- The current multistep estimator evaluates forced root actions with a fixed continuation; it is not a full Bayes-adaptive tree-search planner. Do not present it as one.
- Benchmark H=16 and H=32 feasibility empirically; combinatorial state counts alone do not establish runtime.
- Baseline implementations must be faithful to source papers or excluded with disclosure.
- All method and baseline tuning budgets must be equal and logged.
- Set gate margins in gate_spec.md before running each gate; do not infer margins after seeing gate outcomes.
- No confirmatory seeds, confirmatory configs, or confirmatory outcomes are created in this stage.

## Final G0-AI disposition

**G0-AI: completed as an AI-only adversarial review.**  
**G0-H: not completed; independent human review remains desirable.**  
This is not expert sign-off. The prompt's user-choice STOP 2 remains in force after the freeze package is presented. No experiment or confirmatory seed was run as part of this Stage 0 work.
