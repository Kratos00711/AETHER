# TRIAGE Phase 0 risk register

Status labels: **OPEN** = unresolved; **PROPOSED FIX** = recommendation pending user approval; **CLOSED** = supported by evidence/test. No research-design risk below is treated as closed merely because a proposal has been written.

| ID | Risk | Why it matters | Proposed resolution | Status |
|---|---|---|---|---|
| R1 | T1 mixes contextual Dirichlet rows with latent opponent types | Different generative models and belief states; exact DP changes | Use 3 independent contextual Dirichlet response rows in primary T1; defer latent types to extension | OPEN — approval required |
| R2 | `R_comp` Gaussian noisy-maximum expression is not actual action-selection regret | At tied true action values it is positive due to max-noise optimism even though true regret is zero | Define algorithmic selection regret as `max_a Qbar[a] - E_A[Qbar[a_hat]]`; estimate over repeated finite-budget planner runs and independently evaluate selected action | OPEN — approval required |
| R3 | Split-sample EVPI is treated as if automatically unbiased | Cross-fitting reduces certain selection biases but does not establish unbiasedness/consistency in a finite table | Compare plug-in, split/cross-fit and nested estimators against exact T1 EVPI over a posterior/budget grid; report bias, RMSE and intervals | OPEN |
| R4 | Posterior integration error omitted | Finite number M of posterior model samples adds Monte Carlo error beyond within-model rollouts | Track within-model rollout error and posterior-sample integration error separately | OPEN |
| R5 | Common random numbers induce covariance | Action-value differences and argmax uncertainty are misestimated if estimates treated as independent | Preserve paired per-seed/action results; estimate covariance matrix or paired differences | OPEN |
| R6 | Model/continuation misspecification may be counted as compute regret | More rollouts cannot fix a wrong model or poor continuation policy | Keep model misspecification and rollout-policy approximation as separate limitations/metrics | OPEN |
| R7 | CRR denominator/negative estimator values | CRR is undefined at 0/0 and not a meaningful share if estimates are negative | Return undefined/status plus uncertainty; no silent clipping | OPEN |
| R8 | Scalar KG update assumptions may not match correlated / non-Gaussian rollout table | The absolute-gap KG formula is correct for the stated scalar Gaussian posterior-mean update; common-random-number covariance or non-Gaussian updates may invalidate the scalar approximation | Retain the master-plan absolute-gap form under its assumptions; derive the posterior-mean update variance and compare with exact one-step expected improvement in T1 | OPEN |
| R9 | PROBE likelihood not action-conditioned | No information value if observed response does not depend on the chosen action/context | Define and test `P(response | state, probe_action, theta)`; ensure action changes which posterior row is observed | OPEN |
| R10 | Importance-sampling weights may degenerate | ESS collapse makes reweighted posterior values unreliable | Log ESS; predeclare fresh conjugate posterior sample fallback at the specified threshold; test edge cases | OPEN |
| R11 | H_eff heuristic may overvalue or undervalue information reuse | Myopic probe index may not reflect actual future use | Calibrate against exact Bayes DP in T1 and run sensitivity analysis; compare BAMCP and IDS | OPEN |
| R12 | T1 exact DP may not scale at H=6/8 | Belief count state grows combinatorially with horizon | Build brute-force and DP for tiny H first, measure state count/runtime, then increase H empirically | OPEN |
| R13 | Arena-N prediction may not matter | If opponent model has no decision value, all methods look alike | Mandatory oracle-model vs uniform-model prediction-relevance test before main experiments | OPEN |
| R14 | Search not systematic enough | Prior-art omission could invalidate claims | Five main-text readings per claim are logged; extend citation chaining and authenticated database searches, and obtain senior red-team review | OPEN |
| R15 | TRIAGE acronym collision | Same acronym used by 2026 LLM metacognition preprint | Keep as internal label; choose distinct public project/paper name after review | OPEN |
| R16 | Cross-platform and hash-locked environment not supplied | The CPython 3.13.5 Linux x86_64 lock pins package versions, but not wheel hashes or every platform | Preserve current exact version lock; optionally generate uv/hashed multi-platform lock when resolver access is available | OPEN — portability limitation documented |
| R17 | Paper protocol values incomplete | `delta`, `epsilon`, sample size, exclusions, payoff matrix and seeds are missing | Decide using development-only pilot; freeze before test seed access | OPEN |

## Mathematical counterexample to retain as a regression test

Two actions have identical true expected value zero. Independent value estimates are `Z1,Z2 ~ N(0,1)`. The expression `E[max(Z1,Z2)] - max(E[Z1],E[Z2]) = 1/sqrt(pi)`, approximately 0.56419, even though the regret of selecting either action is exactly zero. This demonstrates why the maximum of noisy estimates cannot be equated with true expected loss from the selected action.

## Approval discipline

R1, R2 and R8 alter details; R18 also separates two evaluation targets of the original proposed method. They are recommendations only. The project owner must approve or revise them before P1. No code implementation should silently assume these proposals are final.
