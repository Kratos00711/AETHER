# Track A claim-to-evidence chart

| Proposed claim | Evidence | Status | Boundary / wording allowed |
|---|---|---|---|
| All five preregistered hypotheses failed | Frozen P9/P10 confirmatory reports and claim ledger | Confirmatory negative result | State exactly for the registered testbeds, estimands and thresholds. Do not imply universal failure. |
| In the one-step THINK/allocator path, rollout sampling estimates a quantity available from posterior means | Source code in `allocator.py`, `triage_policy.py`, `baselines.py`; independent synthetic diagnostic | Source-level fact + exploratory illustration | Restrict to one-step posterior-predictive selection. Does not cover B0/B3 multi-step MCTS or general unknown transition models. |
| Exact B1 would remove some portion of E2/E3/E5 reported gaps | Decision-level posterior states absent from archived results | Not estimable | Do not state a percentage or imply a P9 re-analysis. |
| Exact posterior-mean greedy has zero R_comp in the one-step model | Definition of R_comp and exact posterior-mean Q calculation | Algebraic/source-level within-model result | Zero Monte Carlo rollouts, not zero CPU time. No equal-wall-clock claim. |
| CRR predicted quality-qualified savings in the preregistered positive direction | Registered H5 gate and held-out result | Confirmatory fail | Preserve registered threshold +0.60 and negative observed estimate. |
| Reverse-sign CRR and R_comp component correlations | P10 held-out CSV, post-hoc bootstrap analysis | Exploratory/post-hoc | Association only; no causal claim; do not rewrite registered H5. |
| Arena-N EVPI estimator RMSE approximately follows M^-1/2 | Fresh synthetic posterior states; randomized Sobol quadrature reference | Exploratory/post-hoc | Arena-N only; not a pass of T1/E1 H1. Numerical quadrature, not symbolic exact oracle. |
| Exponential forgetting helps under four tested synthetic shift regimes | E6 preregistered results | Confirmatory bounded support | Standard mechanism; do not claim novelty or broad real-world generalization. |
| AETHER/this framework is novel or state of the art | No completed novelty search and independent expert review pending | Unsupported | Do not make this claim. |


## v3 technical qualifications

- Proposition 1 is conditional on computation randomness being independent of the latent model parameter given observed data; posterior-sampled action selection may violate this condition.
- The reverse H5 direction is a theory-motivated post-hoc interpretation, not a universal law or a corrected confirmatory hypothesis.
- The expanded literature review identifies BMPS and dynamic VOC as missing close baselines; no comparative superiority claim is allowed.
