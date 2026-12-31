# Track A v3 — adversarial technical review

Date: 30 November 2026. Reviewer type: AI-assisted independent-style critical pass over the supplied manuscript and primary-source literature. **This is not an independent human expert review.** It is not represented as external peer review.

## A. Regret decomposition / Proposition 1

**Finding: algebraically valid only with an explicit conditional-independence and averaging statement.** The v2 notation wrote `R_comp(a_c)` as if the selected action were fixed while also allowing a random computation policy. The v3 statement conditions on observed data D, explicitly averages over computation randomness ξ, and requires ξ ⟂ θ | D. Under that condition, the add-and-subtract identity is valid.

**Critical boundary:** if a planner draws a posterior parameter θ and uses that same draw to select its action, then the selected action is generally dependent on θ conditional on D. The v2 proposition cannot simply be carried over to posterior-sampling/Bayesian-adaptive planning. The manuscript now states this limitation. Any future full-trajectory method must derive its own joint decomposition before claiming this identity.

**Terminology:** EVPI(D) is a posterior expectation, not a random variable indexed by a single θ. v3 removes the misleading subscript in the definition.

## B. CRR convention

**Finding: ratio is mathematically bounded only when its denominator is positive.** With nonnegative EVPI and R_comp, CRR lies in [0,1] when EVPI + R_comp > 0. If both are zero, CRR is undefined; it must be represented as NA/status, not coerced to 0 or 1. At either boundary it loses resolution and is scale-free. These properties make it a weak sole allocation signal. Track A retains the original registered H5 outcome and does not reframe the reverse-sign correlation as confirmatory.

## C. H5 direction

**Finding: the proposed post-hoc sign is plausible but not a theorem.** Given CRR = R_comp/(R_comp+EVPI), a lower CRR indicates a smaller computation-regret share; this can be consistent with greater quality-preserving compute savings. However, savings also depend on the allocator, cost model, policy quality constraint, regime mix and estimator error. The sign cannot be inferred as a universal monotonic law from the ratio definition alone. v3 should describe the reverse direction as a theory-motivated post-hoc hypothesis, not as a corrected confirmatory hypothesis. The registered H5 positive-direction failure remains unchanged.

## D. Claims and estimands

1. The decomposition is an identity under stated assumptions, not a new theorem or novelty claim.
2. R_comp is defined relative to the Bayes action under the posterior predictive values. It is not automatically the same as every implementation's empirical rollout regret unless the action distribution and expectation are aligned.
3. “Zero simulations” for exact B1 does not mean zero computational cost. Equal-wall-clock comparison is absent.
4. The B1 synthetic-state diagnostic cannot quantify the original E2/E3/E5 treatment gaps because archived decision-level posterior states are absent.
5. H5 component correlations are post-hoc associations; no causal allocator claim follows.
6. Arena-N Sobol quadrature is a numerical reference with estimated error, not a symbolic exact oracle and not evidence that T1 H1 passed.

## E. Literature positioning

The six closest works are not all equivalent baselines. BMPS [3] and Sezener & Dayan [6] are especially close algorithmic/metareasoning comparators; Tuisov [13] is a broad theoretical formulation; Muppidi et al. [17] make real-time delay explicit; Massas & Indelman [18] target robust certification; Al Nazi & Dipta [14] share prospective portfolio allocation but in a different LLM task setting. Goodman & Lucas [15] and Sezener [20] are additional directly relevant papers. The v3 literature section now states the missing baseline limitation explicitly.

## F. Required author/expert decisions

- Have a human researcher with expertise in Bayesian decision theory or metareasoning verify the conditional-independence condition and the intended estimand.
- Decide whether all future AETHER planners will satisfy ξ ⟂ θ | D. If not, derive a generalized decomposition.
- Confirm the exact authors' AI-use disclosure, funding, conflicts, affiliations and data/code release permissions.
- Check final citation style against the selected venue.

## Verdict

The Track A v3 technical framing is clearer and more defensible than v2. No mathematical counterexample to the explicitly conditioned identity was identified. The main substantive risk is extending that identity to posterior-sampled or adaptive planners without satisfying the independence assumption. External human review remains outstanding; therefore Track A is not declared fully closed or submission-ready.
