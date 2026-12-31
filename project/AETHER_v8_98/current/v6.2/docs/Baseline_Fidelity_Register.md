# AETHER v6 — Baseline fidelity register

**Rule:** a baseline is either implemented from its published algorithm and passes its own correctness checks, or it is marked excluded. A heuristic with a familiar name is not a faithful baseline.

| Baseline | Canonical target | Correct task / role | v6 implementation and evidence | Remaining acceptance gate |
|---|---|---|---|---|
| BMPS | Callaway et al., *Learning to Select Computations* | Metalevel policy over computation actions | One-parameter prediction and multi-option Beta-Bernoulli metalevel tasks; VOI1, VPI, VPI-sub, cost; constrained weights; GP Bayesian optimization; exact metalevel DP, meta-greedy and blinkered references; unit tests. v6.4 source audit corrected multi-option VPI from E[(max theta - current best)+] to the canonical E[max theta] - max E[theta] expression; closed-form two-uniform-arm regression test added | Horizon semantics repaired in v6.15 (h total actions, final action STOP, max h-1 computations); still requires tuning parity, canonical k=2..5 evaluation, paper BO/selection/test budgets, holdout parity, overhead audit, full source-level audit of VOI1/VPI-sub and MC error |
| DQN (Bernoulli metalevel) | Callaway et al., *Learning to Select Computations*, Section 4.2 | Off-the-shelf deep-RL comparator for the Bernoulli metalevel MDP | v6.63 transparent vanilla replay-based DQN variant with Beta-belief state, k compute actions + STOP, posterior-predictive transitions, `-lambda` compute reward and posterior-best-mean terminal reward; tiny development smoke only | Exact author implementation/hyperparameters not specified in main text; 5,000,000-step training and 2,000 test episodes/condition not executed; source/supplementary parity, tuning parity, cost-grid resolution and matched resource accounting remain open; do not claim exact reproduction or baseline acceptance |
| Hierarchical-UCB development heuristic | AETHER restricted Gaussian root-group pilot | Diagnostic comparator only; not canonical UCT/MCTS | Group-level UCB followed by leaf-level posterior-mean/UCB selection; no general search-state graph, persistent child-state UCT trees, or rollout closure | Retain only under the explicit label `hierarchical_ucb`; exclude from canonical UCT claims and G4 canonical-baseline acceptance |
| Finite-MDP UCT reference (v6.20) | Generic finite-horizon MDP reference implementation | Structural/toy validation only; not canonical Gaussian VOC UCT | Persistent `(state, remaining_horizon)` nodes, UCB1 action selection, stochastic transition sampling, child expansion, random rollout closure and discounted backup; exact finite-horizon DP oracle | Keep labelled `finite_mdp_uct_reference`; source-specific Gaussian metareasoning state/observation/rollout fidelity and matched-budget experiments remain outstanding; exclude from canonical G4 acceptance |
| Static VOC | Sezener & Dayan, 2020 | MCTS computation selection using static value function | v6.25 adds stochastic-transition PST static \(\phi_n\) recursion and Definition 3 one-step VOC(phi) estimates over correlated Gaussian leaf posteriors; finite height-4 binary PST builder with 32 frontier state-actions | Partial Algorithm 1 integration now present: persistent UCT tree per successor state, expansion/rollout, cumulative rollout-return samples and Gaussian update. v6.27 dependence audit found material finite-budget mean bias at depths 4/5 and poor descriptive interval hit rates in several conditions; Gaussian likelihood/posterior uncertainty is NOT calibrated. Must validate bias and likelihood across independent environments, all frontier leaves and exploration settings; depth-7/128-arm convergence, paper tuning parity and full budget grid remain outstanding; G4 remains open / not passed |
| Dynamic VOC | Sezener & Dayan, 2020 | MCTS computation selection accounting for future computations/actions | Dynamic \(\psi_n\) values and one-step VOC-greedy using nested Monte Carlo for independent Gaussian deterministic bandit-tree | Validate expected-max estimates, quantify nested-MC error, add paper-style reference test; v6.18 pilot now returns method-native dynamic psi terminal decision and separates exact all-zero stopping from noisy nonpositive-MC heuristic |
| IDS | Russo & Van Roy | Object-level online action selection | Squared expected instantaneous regret / posterior mutual information about optimal action; two-point action-mixture search; independent Beta-Bernoulli arms; unit tests | Posterior-sample convergence and canonical benchmark replication; correlated-arm extension |
| V-IDS | Russo & Van Roy variance-based variant | Object-level online action selection | Published variance-based information ratio using \(v(a)=\mathrm{Var}(\mathbb E[R_a\mid A^*])\); independent Beta-Bernoulli arms; unit tests | Posterior-sample convergence and canonical benchmark replication |
| KG | Canonical knowledge gradient | One-step information acquisition / ranking | Exact one-step KG for independent Beta-Bernoulli arms; exact predictive outcome integration; exact one-step reference tests; v6.14 two-step DP counterexample confirms it is myopic and not an exact multi-step planner; input validation | Canonical numerical cross-check, policy-level benchmark integration, matched budgets; do not label as multi-step optimal |
| BAMCP | Guez, Silver & Dayan | Bayes-adaptive sequential planning | v6.1 root-sampled UCT now registers expanded child information states so later simulations can traverse deeper nodes; one posterior model per simulation is held fixed through the trajectory; separate true-world/planner RNG streams; diagnostics and tree-depth tests; batch-probe transition semantics; exact Bayesian BAMCP is restricted to `learning_rate=1` | Canonical paper-level source audit, independent toy-reference replication, exact-DP calibration ladder, tuning parity, matched budgets; G1 remains not passed because corrected 32-root pilot did not beat depth-2 expectimax |
| Exact Bayes-adaptive DP | Dynamic programming oracle | Small-instance calibration only | Finite-horizon stateful Beta-Bernoulli DP with memoization | Independent brute-force enumeration and state-count scaling audit |
| AETHER THINK | Proposed method | Metareasoning stopping | Component-specific marginal R_comp reduction/cost interface; generic COMPUTE/PROBE/ACT router | Full estimator-to-planner integration and matched comparison against BMPS/VOC |
| AETHER allocator | Proposed method | Shared computation allocation | Greedy absolute marginal R_comp reduction per cost; minimum-share floor and deadlines; CRR excluded | Multi-agent integration, G3 headroom, fairness and wall-clock tests |

## Fairness and comparability

IDS/V-IDS/KG choose environment-level information-gathering actions; BMPS and VOC choose computations; BAMCP chooses object-level actions in a Bayes-adaptive planning tree. These are not interchangeable actions. Compare them in role-appropriate panels on a common underlying Bayesian problem; do not collapse them into a single leaderboard. If a method is not defined for a task, mark it N/A rather than inventing an adaptation and calling it canonical.

## Tuning parity

Each method receives the same development roots, number of hyperparameter/configuration evaluations, compute allowance, and objective within its task. Report method-specific required parameters, tuning trials, selected values, and runtime. Freeze all choices before confirmatory seed generation.


### v6.6 audit note

The previous V-IDS implementation used the sum over both reward outcomes when constructing E[Y_a | A*=j], which collapses to one for each nonempty class. v6.6 repairs this to the joint success probability divided by P(A*=j). Direct same-draw reconstruction tests now guard the variance-information formula. IDS/V-IDS have a four-state Monte Carlo convergence diagnostic (5k–50k vs 500k reference); KG has exhaustive one-step Bernoulli outcome enumeration tests. These are partial source-level checks only; IDS, V-IDS and KG remain short of full canonical benchmark acceptance.


### v6.7 IDS/V-IDS optimizer note

The two-point mixture search now uses analytic endpoints/stationary points rather than bounded scalar optimization. Zero-information denominators are no longer floored, and diagnostics distinguish 0/0 from positive/0. The optimizer passed 2,500 randomized comparisons against independent pairwise analytic enumeration (k=2..8). This validates the numerical optimizer, not full canonical IDS/V-IDS fidelity. G4 remains open.


### v6.14 KG horizon applicability

`kg_values` is explicitly a one-step expected increase in terminal best posterior mean for independent Beta-Bernoulli arms. An exact two-step finite-horizon DP counterexample demonstrates that its first action can differ from the two-step optimal first action. This is consistent with the canonical myopic definition, not an implementation failure. See `docs/KG_Horizon_Applicability_Audit_v6_14.md`.


### v6.15 BMPS horizon audit

A source-level comparison against Callaway et al. found the episode evaluators and exact metalevel DP allowed `h` computations followed by an implicit stop, whereas the paper defines `h` total metalevel actions and mandates STOP as the final action. The code now enforces at most `h-1` computations. Targeted regression suite: 16 passed. Full suite timed out and remains NOT VERIFIED. This repairs a task-fidelity defect but does not close BMPS paper-scale replication or G4. See `docs/BMPS_Horizon_Fidelity_Audit_v6_15.md`.


### v6.20 — finite-MDP UCT reference

See `docs/UCT_MCTS_Reference_Implementation_v6_20.md`. Generic finite-state UCT is validated on a toy tree, but is not yet source-faithful to the Gaussian VOC MCTS comparator.

### v6.21 Gaussian UCT groundwork

Added a multivariate conjugate-Normal posterior primitive and optional continuous transition sampler in generic UCT. Correlated Gaussian updates are checked against precision-matrix algebra. This makes continuous observation sampling possible without discretization, but does not yet encode the paper-specific partial search graph, rollout return generation, computation policy or benchmark. Generic UCT remains excluded from canonical Gaussian VOC acceptance. See `docs/Gaussian_Posterior_State_Primitives_v6_21.md` and `CURRENT_STATUS_v6_21.md`.

### v6.23 — Sezener–Dayan PST value-semantics reference

Added a restricted deterministic partial-search-tree representation with Gaussian leaf state-action values. Static `phi_n` is evaluated by inserting posterior means at leaves before recursive maxima; dynamic `psi_n` is estimated by joint Gaussian sampling and recursive maxima. A leaf computation observes `Q*_0(leaf) + Normal(0,r)` and updates the correlated posterior. A Jensen/boxes counterexample and a one-computation Proposition 1 sandwich check pass. This is a minimal value-semantics reference, **not** the paper's full VOC-greedy/UCT algorithm or stochastic bandit-tree benchmark. G4 remains OPEN / NOT PASSED. See `docs/PST_Value_Semantics_Reference_v6_23.md`.

### v6.24 — stochastic bandit-tree environment

Added a source-derived depth-7 (128-arm) binary bandit-tree environment with .75 probability of reaching the requested LEFT/RIGHT subtree, correlated Gaussian arm means and .1 observation-noise SD, plus uncorrelated Uniform(.45,.55) means and .01 observation-noise SD. Exact bottom-up ground-truth root Q-values and objective simple regret are implemented. The paper's RBF scale=1 does not specify the input coordinate convention in Appendix D; current binary-path-vector RBF is an explicit operationalization and must not be presented as author-code-identical. This is environment infrastructure only: VOC(phi) computation selection, correlated posterior learning from rollouts, UCT rollout sampler integration, tuning and benchmark replication remain open. G4 remains OPEN / NOT PASSED. See `docs/Bandit_Tree_Environment_v6_24.md`.


### v6.25 — stochastic PST and VOC(phi) reference

Added transition-weighted static PST recursion and one-computation Definition 3 VOC(phi) estimates. The height-4 binary PST with 32 frontier state-actions was cross-checked against exact full-environment root Q-values by populating frontier values with exact underlying Q*. The VOC estimator uses common random numbers and reports MC SE; negative finite-MC estimates are not clipped. This remains a component-level reference: Algorithm 1's UCT-tree map, expansion and rollout-return generation are not integrated. The paper omits VOC(psi) in the stochastic bandit-tree experiment because of computational expense; no VOC(psi) result is claimed.

A source-notation audit also corrected v6.24 observation-noise parameters: N(0,0.1) and N(0,0.01) are now treated as variances, consistent with the paper's Normal covariance notation and supplement's N(0,sigma^2) convention. v6.24 historical results remain preserved but are not valid under corrected noise settings. See `docs/Stochastic_PST_VOC_Phi_v6_25.md`. Targeted combined tests: 41 passed; compileall passed; full suite NOT VERIFIED (300s timeout at about 78%). G4 remains OPEN / NOT PASSED; no confirmatory seeds generated.


### v6.26 — UCT rollout sampler integration

Added a stateful UCT simulation API and one persistent UCT tree per sampled PST-leaf successor state. Each leaf computation samples its first stochastic transition, then obtains one cumulative rollout return from the successor's UCT tree; rollout returns can update the correlated Gaussian leaf posterior through an explicit likelihood-variance parameter. A repeated-path test caught and fixed a sample-return bug where only terminal value (rather than accumulated path reward) was returned after revisiting an expanded child. On one depth-3 development instance, eight independent 2,000-sample replicates gave pooled mean 0.45897 versus exact Q*=0.46517; mean absolute replicate bias 0.00630. Mean rollout variance 0.05736 was much larger than terminal arm noise variance 0.0025, so the latter must not be used blindly as the Gaussian likelihood variance. Samples are adaptive/non-stationary; this is partial Algorithm 1 integration, not full paper replication. Targeted tests 33 passed; compileall passed; full suite NOT VERIFIED. G4 remains OPEN / NOT PASSED. See `docs/UCT_Rollout_Sampler_Integration_v6_26.md`.

### v6.33 — UCT exploration tuning / held-out diagnostic

Exploration coefficients {0.5, sqrt(2), 2.0} are selected using 8 tuning worlds per depth/reward-model condition and evaluated on 16 disjoint held-out worlds. Tuning selection matched the lowest held-out grid mean in 1/4 conditions only. This is a development hyperparameter-stability diagnostic, not canonical UCT tuning parity or confirmatory evidence. Equal rollout-return sample counts do not imply equal internal tree-simulation counts because terminal first transitions bypass UCT; internal simulations, node counts and wall-clock time are separately recorded. No G4 promotion.


## v6.40 UCT instrumentation note

The AETHER persistent UCT rollout implementation now exposes exact visited-state keys and per-state node visit counts through policy extraction diagnostics. This improves auditability only; it does not establish canonical benchmark fidelity, calibrated Gaussian likelihoods, or matched wall-clock computation.

### v6.60 canonical-baseline coverage audit

The v6.60 source/code/test audit consolidates the active comparator scope and open acceptance items in `docs/review/AETHER_v6_60_Canonical_Baseline_Fidelity_Audit.md` and its machine-readable companion. The key conclusion is that role-specific implementations exist, but no full paper-scale, independently reviewed, matched-budget baseline suite is complete. In particular, generic finite-MDP UCT and `hierarchical_ucb` are not canonical Sezener–Dayan UCT; KG is a one-step index; BMPS's paper protocol is encoded but not executed at full scale; Static/Dynamic VOC remain partial with rollout calibration concerns; IDS/V-IDS are restricted independent Beta-Bernoulli specializations; BAMCP's canonical source fidelity remains under review and G1 is not passed.

The v6.60 audit also repaired a documentation/validation mismatch in the arbitrary-precision IDS reference: the code now enforces the documented 2–5 arm, Beta-shape >= 0.5 domain. This is a validation-boundary correction only. G4 remains OPEN / NOT PASSED.

### v6.61 — persistent UCT rollout likelihood audit

The retained v6.26 calibration summaries show a negative average deviation from exact Q* in one small depth-3 development instance. This is not an identified pure Monte Carlo bias: persistent UCT returns reflect an evolving, finite-search continuation policy, so deviation from optimal Q* conflates policy-approximation gap and sampling error. The retained JSON has replicate summaries only, not ordered rollout values; autocorrelation, HAC, batch-means and within-run drift cannot be reconstructed. New ordered-sequence diagnostics are sensitivity tools only and do not certify a Gaussian likelihood. No rollout likelihood variance is accepted; G4 remains OPEN / NOT PASSED. See `docs/review/AETHER_v6_61_VOC_Rollout_Calibration_Audit.md`.

### v6.62 BMPS paper-grid and reference feasibility audit

The paper-reported multi-option task is k=2..5, h=25 total actions (24 computations), cost range 1e-4..1e-1, 10×1,000 training episodes, five candidates × 5,000 selection episodes, and 2,000 held-out test episodes per condition. The exact discrete cost vector is not specified in the paper prose; the seven-point geometric grid in `docs/review/AETHER_v6_62_BMPS_Grid_Preflight.json` is only a proposal. DQN is a paper comparator but is absent from the active package. Current GP/EI optimizer internals and 3,000 feature-MC draws/call are not verified as author settings. Exact-DP count-state upper bound reaches 131,128,140 at k=5/h=25; no full-grid feasibility evidence exists. BMPS validation now fails closed on NaN/invalid weights, malformed Beta beliefs, fractional exact-DP counts and invalid costs/horizons; the protocol rejects duplicate seeds within partitions. This is not a paper replication; G4 remains OPEN / NOT PASSED. See `docs/review/AETHER_v6_62_BMPS_Paper_Grid_and_Exact_Reference_Audit.md`.

### v6.63 — DQN comparator implementation variant

A vanilla replay-based DQN now implements the source-defined Bernoulli metalevel MDP (Beta(1,1) priors; posterior-predictive arm computations; `-lambda` computation reward; posterior-best-mean STOP reward; final STOP action). The implementation exposes state encoding, action mask, replay, MLP, optimizer, target update and epsilon schedule. Callaway et al. report 5,000,000 DQN training steps, but the main paper does not provide enough architecture/optimizer/replay detail to claim exact author-code reproduction. The v6.63 one-condition 5,000-step smoke is not paper-scale or inferential. DQN remains **implemented variant / fidelity not accepted** pending supplementary-source resolution or reviewer approval, 5M-step training, paper test budgets and matched resource accounting. See `docs/review/AETHER_v6_63_DQN_Baseline_and_Exact_DP_Feasibility.md`.

### v6.63 — exact-DP resource probe

Bounded exact-DP resource measurements were collected only for k=2..5 and h=4/6/8. The largest measured case (k=5, h=8) visited 19,448 memoized states, took 0.2366 s, and used 3,570,872 bytes of Python-traced peak allocation. These small-horizon results do not establish h=25 feasibility and do not supersede the combinatorial k=5/h=25 upper bound of 131,128,140 states. No large or paper-horizon DP sweep was run. G4 remains OPEN / NOT PASSED.

### v6.69 — measurement coverage amendment

BMPS GP-BO tuning and budget-separated protocol now expose development objective counts, development/shortlist/test episode counts, computation/STOP decisions, posterior feature-MC scalar variates and phase timing. An isolated subprocess harness captures direct-child peak RSS and CPU on POSIX plus parent-observed wall time. These are measurement adapters, not algorithm-fidelity approvals or matched-resource evidence. GPU memory and detached descendants remain outside the measurement contract; BMPS temporary module-global wrappers must not run concurrently with other BMPS calls in threads. Full integrated suite remains NOT VERIFIED; G4 remains OPEN / NOT PASSED.

### v6.72 resource-unit enforcement

The resource contract now distinguishes `voc_leaf_computations`, `bamcp_root_simulations`, and `finite_horizon_uct_simulations` as separate native units. Equal-wallclock panels may compare heterogeneous methods on shared time/resource dimensions while reporting native counters separately. Equal-simulation and joint-cap panels require the same declared native unit across all methods. This prevents a caller from presenting VOC computations as UCT/BAMCP simulations. It does not certify algorithm fidelity or scientific resource equivalence.
