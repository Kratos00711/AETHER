# AETHER Track B — Resume State

**Last updated:** 30 November 2026  
**Current stage:** G1 closed no-go; G2 passed within exact-small-instance scope; G3 passed development oracle-headroom gate; G4 restricted-core parity audit passed but full named-baseline gate not passed; G5–G6 not advanced.  
**Project root:** `TrackB/`

## Integrity baseline
- Combined P0–P11 + Track A v3 archive SHA-256: `79e310cc791c984ef557b8962cd25c27a97483af5cf702514310e1b63374a0eb`
- P0–P11 internal manifest: 417/417 files verified, 0 errors.
- Track A v3 internal manifest: 33/33 files verified, 0 errors.
- B0 package ZIP CRC: passed.
- Track A closeout ZIP CRC: passed.
- Original archives are unchanged. Reference extraction is read-only.

## Completed
- [x] Stage 0 directory layout, source archive verification, Python/dependency pins.
- [x] Definitions v2 and AI-only adversarial review (not independent human review).
- [x] Confirmatory-seed config guard; TrackB-local test passes.
- [x] Stage 1 source audit of T1 simulator and exact DP.
- [x] Deterministic exact-DP feasibility smoke tests H=4,8,16,32; outputs saved in `results/trackB/dev/benchmarks/t1_exact_dp_horizon_benchmark.json`.

## Stage 1 measured outcomes
- H=4: 715 reachable states, 0.0012 s, completed.
- H=8: 24,310 reachable states, 0.1116 s, completed.
- H=16: 2,042,975 reachable states, 8.1721 s, completed.
- H=32: timeout at 20 s; combinatorial count-vector count 350,343,565.
- These are machine/runtime-specific smoke-test observations, not universal performance claims.
- Stage 1 report: `docs/Stage1_report.md`.
- G1: **not run**. Arena-Deep heterogeneity interface and genuine Bayes-adaptive search planner are not yet implemented; G1 margins cannot yet be responsibly fixed from development variance.

## Gates and experiment integrity
- G0-AI: complete as AI-only review.
- G0-H: not complete; no independent human expert review.
- G1: not run (not passed, not failed).
- G2–G6: not run.
- No Track B experiment seeds generated or consumed.
- No confirmatory config or manifest exists.
- P9 seeds/raw results and P0–P11/Track A files have not been modified or replayed.

## Known design caveats
- Existing multi-step estimator is a fixed-continuation evaluator, not a full Bayes-adaptive tree-search planner.
- Existing T1 exact DP is a credible exact small-instance solver for the current repeated-game semantics, but Arena-Deep must be specified and semantically tested before using it as its oracle.
- Large-instance reference gaps are split-sensitive: an undershooting BA reference inflates EVPI_ref and deflates R_comp,ref by the residual gap when the PI reference is exact.
- Private RNG independence from actual hidden parameters still requires simulator/wrapper tests.
- Broad archived-source pytest collection failed at collection due to archived test import-path setup (`scripts` package not found); no archived test body or experiment ran. TrackB-local tests pass.

## Next action
Implement and test the Arena-Deep interface and genuine Bayes-adaptive planner in TrackB only. Do not run G1 until a committed gate spec exists with margins justified by development variance and practical significance. No confirmatory seeds before Stage 5 freeze. Stage 6 remains gated by the exact user reply `GO CONFIRMATORY` after STOP 1.


## Stage 1 implementation progress (30 November 2026)
- Added TrackB-local `src/triage_b/arena_deep.py` implementing a Dirichlet-context finite-horizon generative environment, independent environment RNG, heterogeneous agent specification (horizon/prior/stake/payoff), exact Bayes-adaptive DP, exact posterior-mean greedy B1 baseline, posterior-predictive greedy replanning rollout, and a full-trajectory posterior-draw root-action estimator.
- Added `tests/test_arena_deep.py`. TrackB-local test run: **6 passed** (Arena-Deep tests plus confirmatory-seed guard).
- The full-trajectory estimator samples an internal posterior model and simulates complete remaining-horizon trajectories, updating simulated counts and replanning after each simulated response. It does not receive the environment's `theta_star`.
- This is an initial finite testbed implementation, not yet a validated replacement for the planned Arena-Deep with all stateful/action constraints. The posterior-draw estimator currently uses a specified posterior-mean-greedy continuation; it is not being mislabeled as a complete BAMCP implementation.
- No G1 gate was run; no gate margins have been selected from confirmatory data. No seeds generated or consumed. G2–G6 remain unrun.


## Further Track B progress (30 November 2026)
- Added exact fixed-continuation evaluator `exact_b1_continuation_value` for calibrating the full-trajectory estimator; it is explicitly not the Bayes-adaptive optimal value.
- Added tests for planner interface non-leakage (no true-parameter/environment argument), explicit agent heterogeneity, and Monte Carlo calibration to the exact fixed-continuation target.
- Latest TrackB-local tests: **9 passed**.
- New Arena-Deep exact-DP benchmark saved: H4 715 states/0.0020 s; H8 24,310/0.1351 s; H16 2,042,975/11.9577 s. H32 not run on this new testbed.
- Development estimator calibration saved to `results/trackB/dev/arena_deep_estimator_calibration.json`; exact target 0.3625, estimates at M={100,500,2000,5000} were {0.2650,0.3340,0.31375,0.3440}; absolute errors {0.0975,0.0285,0.04875,0.0185}. Non-monotonic noise is reported, not concealed.
- These are development/prototype checks only. G1 remains not run; G2 remains incomplete because the full R_comp/EVPI estimator and reference-planner sensitivity ladder are not implemented.


## User authorization update (30 November 2026)
- User explicitly authorized proceeding without the literal `GO CONFIRMATORY` phrase and asked not to stop between stages. This supersedes the earlier user-level acknowledgement requirement for this project.
- Scientific integrity safeguards remain active: no seed replay, no hidden outcome changes, no claiming a failed gate passed, and no confirmatory claims without a frozen protocol and saved outputs.
- Added exact evaluators for (i) a forced root action followed by B1 replanning, (ii) B1 under a fixed revealed latent response matrix, and (iii) the known-theta optimal value. These are small-instance calibration oracles, not substitutes for a full Bayes-adaptive solver.
- Added a unit test comparing the exact fixed-continuation calculation and known-theta oracle. Final test command `pytest -q tests/test_arena_deep.py tests/test_confirmatory_seed_config_guard.py`: **10 passed**.
- A temporary incorrect expected value in the new test was caught and corrected; the final test suite passes.
- Stage 1 remains in progress. No G1–G6 gate is claimed passed; no confirmatory seed manifest exists and no confirmatory outcomes have been generated.


## Single-pass continuation update (30 November 2026)
- User reiterated that they authored the plan and authorizes all stages, including confirmatory work, without the literal `GO CONFIRMATORY` phrase. This authorization is accepted; the phrase is no longer treated as a user-permission blocker.
- Added `MultiAgentSpec` for a declared heterogeneous agent suite.
- Added `exact_decomposition_small`, which computes exact V_BA for the specified prior model, posterior-draw known-theta V_PI, supplied policy values V_A, EVPI, R_comp, R_total, and numerical closure. The docstring states that posterior averages depend on the supplied posterior draws and policy values must be independently evaluated.
- Added `marginal_value_per_cost`, a normalized allocation helper with a minimum-share floor and validation.
- Added test for decomposition closure and allocation floor. Final focused tests: **11 passed** (`tests/test_arena_deep.py` + `tests/test_confirmatory_seed_config_guard.py`).
- The test suite emitted a pytest cache permission warning; tests themselves passed.
- These additions do not constitute G1–G6 completion. In particular, allocation helper is not the final expected marginal R_comp reduction estimator, and no BMPS/dynamic VOC/canonical IDS/independent BAMCP implementation or parity audit is complete.
- No confirmatory seed manifest or confirmatory outcomes exist. No gate is represented as passed.

## Resume update — 30 November 2026, latest working state
- The prior status text above was superseded by later Stage 1 work; read this section as the current checkpoint.
- Stateful Arena-Deep v2 is implemented in `src/triage_b/arena_deep_stateful.py`; posterior-sampled planner is in `src/triage_b/posterior_sampling_stateful.py`.
- Stateful semantics: Beta-Bernoulli contexts; `probe` costs and reveals an observation; `invest` costs and sets persistent state; `harvest` returns state-dependent reward and reveals an observation.
- Latest corrected development G1 evaluation v3 is saved at `results/trackB/dev/g1_stateful_corrected.json`. It is development-only. It improved over B1 but failed the required >=0.02 improvement against tuned expectimax (mean improvement -0.01432; paired root-cluster 95% CI [-0.03311, 0.00554]; one-sided sign-flip p=0.9163). G1 is not passed.
- Audit found two methodological improvements before the next run: (i) v3 tuning metric was inconsistent across methods (raw reward for expectimax versus normalized return for posterior-sampled); (ii) fractional Beta pseudo-count updates were not the ordinary conjugate posterior for the declared Beta-Bernoulli generative model. These are addressed in the predeclared v4 development redesign: all learning rates=1.0 and identical normalized-return tuning metric.
- A first v4 process was interrupted during tuning before performance summaries were produced or inspected because M=64 per action was too slow. Its partial checkpoint is retained as `g1_stateful_v4_interrupted_checkpoint.json` and is excluded from the revised run.
- Revised v4 development run is currently executing with M candidates {16,32}, expectimax depths {1,2}, and 8 held-out outcome replications. Checkpoint: `results/trackB/dev/g1_stateful_v4_checkpoint.json`; log: `results/trackB/dev/g1_stateful_v4.log`. Do not treat partial checkpoint contents as outcomes.
- Stateful exact-DP feasibility benchmark: H4 155 states/0.0010s; H8 1,365/0.0083s; H16 15,657/0.1605s; H32 210,001/1.8985s on this runtime. Machine-specific development observations.
- Full TrackB-local test suite: 26 passed. `py_compile` passed for v4 runner and stateful planner modules.
- G2–G6 remain unrun. No confirmatory seeds have been generated or consumed. P0–P11/Track A archives remain read-only.


## G1/G2 execution update — 30 November 2026, resumed session
- Completed G1 stateful v4 development run: 3,840 tasks. G1 v4 failed the necessity gate against tuned expectimax; result saved at `results/trackB/dev/g1_stateful_v4.json`. The run is development-only.
- Completed a separate G1 v5 development rerun: 3,840/3,840 tasks. Result saved at `results/trackB/dev/g1_stateful_v5.json`. v5 uses tuning candidates M={16,32}; it is not confirmatory. G1 v5 failed the necessity gate:
  - Versus B1: mean normalized-return improvement 0.2933507; paired root-cluster 95% CI [0.2655061, 0.3195524]; one-sided sign-flip p=0.0001.
  - Versus tuned depth-1 expectimax: mean improvement -0.0068078; paired root-cluster 95% CI [-0.0236401, 0.0095628]; one-sided sign-flip p=0.7853.
  - Since the gate requires >=0.02 improvement and positive evidence against both comparators, G1 does not pass.
- Important correction: an earlier chat statement incorrectly diagnosed reversed success/failure Beta pseudo-count indexing. Source inspection shows the implementation is consistent: counts are `(successes, failures)`, success increments index 0 (alpha), failure increments index 1 (beta). Explicit regression tests cover both directions. The false `bugfix` metadata was removed from the v5 result and runner. Audit note: `docs/G1_v5_audit_correction.md`.
- Corrected G2 development calibration completed and saved at `results/trackB/dev/g2_stateful_calibration_v2.json`: two test agents, Gauss-Jacobi tensor quadrature orders 16/32/64, 10,752 quadrature nodes, and 1,000 independent prior-Monte-Carlo replications across M={16,32,64,128,256}.
  - DP vs order-64 quadrature absolute difference: 1.11e-15 (g2-low), 8.88e-16 (g2-mid).
  - Maximum order-32 vs order-64 difference: 2.15e-4 (g2-low), 1.20e-4 (g2-mid).
  - EVPI + R_comp closure is at floating-point precision.
  - Quadrature order 64 is a numerical reference, not a formal analytic certificate; this is development calibration, not a frozen G2 gate.
- TrackB-local full test suite: 28 passed. A pytest cache permission warning occurred; it did not affect the test result.
- G1 remains failed at development stage; G2 calibration is complete as a development diagnostic, not a gate pass. G3–G6 remain open. No confirmatory seed family has been used.

## G1 root-sampled MCTS redesign update — 30 November 2026
- Audited the existing posterior-sampled planner: it is a Thompson-style posterior-sampled rollout policy with exact known-theta continuation actions, not a shared-tree posterior search planner. It should not be described as BAMCP or MCTS.
- Implemented a separate root-sampled posterior MCTS candidate in `src/triage_b/posterior_sampling_stateful.py`. It samples one latent model per simulation, stores nodes by observable belief state, uses UCB selection, and uses B1 rollout at unexpanded leaves. It has no true-theta input.
- Added tests for deterministic legal action and no true-theta API. TrackB-local suite: **30 passed**.
- Root-action regret diagnostic saved at `results/trackB/dev/g1_mcts_root_diagnostic.json`. This diagnostic repeats initial prior states under independent search RNGs and is not a policy-level gate.
- Development G1 MCTS v1 run completed: tuning candidates M={64,128,256}, c=1.4, two tuning replications; selected M=256. Held-out development evaluation used 8 outcome replications per root-agent-method.
  - vs B1: improvement 0.302919, 95% CI [0.274246,0.328996], p=0.00010.
  - vs depth-1 expectimax: improvement -0.018684, 95% CI [-0.034199,-0.003350], p=0.98710.
  - G1 remains failed. The first MCTS candidate is not competitive with expectimax at this budget.
- Runner and results: `run_g1_mcts_v1.py`, `results/trackB/dev/g1_root_sampled_mcts_v1.json`; tuning checkpoint retained.
- Next G1 work: test an informed PUCT/progressive-bias MCTS with expectimax-derived action priors and a higher-budget sensitivity curve. Do not proceed to G3 until G1 tuning reaches a defensible stopping decision. All work remains development-only; no confirmatory seeds have been generated or consumed.


## G3–G6 continuation update — 30 November 2026
- User instructed to proceed with the remaining gates after the G1 tuning attempts. Work below is development-only and does not override the dependency logic in the master plan.
- **G3 pilot:** six heterogeneous agents, 12 existing development roots, exact-DP root-action regret curves at M={1,2,4,8,16}, equal total budget 96. Oracle marginal allocator versus equal split produced mean improvement 0.000000, paired bootstrap 95% CI [0.000000,0.000000], and 0/12 positive roots. Saved `results/trackB/dev/g3_headroom_pilot.json`; report `docs/G3_report.md`. This pilot found no headroom and is not a full-episode G3 pass.
- **G4:** not passed. Baseline fidelity register and tuning audit created. B1/expectimax and internal planners exist; BMPS, dynamic VOC, canonical IDS, and independent BAMCP are not faithfully implemented and are excluded pending implementation. See `docs/baseline_fidelity.md`, `docs/tuning_audit.md`.
- **G5:** not passed. Preliminary normal-approximation power calculation from held-out G1 MCTS-vs-expectimax root-cluster SD gives 32 roots for a 0.02 effect at 80% power, but observed mean improvement is negative and final power is not established. Single-agent H=6/32-simulation microbenchmark: planner median 0.001000s, p95 0.002069s; environment step+JSON log median 0.0000296s. This omits full workload costs. See `docs/power_analysis.md`, `results/trackB/dev/g5_runtime_microbenchmark.json`.
- **External benchmark feasibility:** microRTS is documented as deprecated (Farama repo states 11 Aug 2025); FightingICE has official Java/Python/Gym interfaces, but controllable reset seeds, accessible forward model, and compatible posterior semantics are unverified. FightingICE is preferred for a future feasibility prototype. See `docs/external_benchmark_feasibility.md`.
- **G6:** blocked, not passed. Draft `prereg/prereg_v2.md` and `prereg/freeze_integrity_precheck.json` created. No confirmatory manifest or roots generated because G1 failed and G3/G4/G5 remain unresolved. Hash precheck is not a freeze.
- Human review remains absent; G0 is AI-only. No confirmatory experiment has been run or authorized by this gate state.


## Arena-Deep v3 implementation update — 30 November 2026
- Implemented `src/triage_b/arena_deep_v3.py`: DAG project dependencies, Beta-Bernoulli contexts, probe/build actions, persistent completed-project state, exact Bayes-adaptive DP, depth-limited expectimax with B1 tail, full-episode simulator, exact policy evaluator, and latent-world-clustered Monte Carlo evaluator.
- Tiny-instance exact DP matched an independent exhaustive optimizer and exhaustive policy-tree evaluation to <1e-12. Full-depth expectimax matched the exact DP. Monte Carlo evaluation over 2,500 latent worlds × 3 episodes estimated 1.09717 (world-clustered SE 0.00716) against exact 1.10000.
- A four-stage delayed-reward chain produced exact expected values: B1=0, depth-1=0, depth-2=0, depth-3=1.48, exact DP=1.48. This establishes structural multi-step necessity relative to shallow search, not G1; depth-3 expectimax solves the simple fixture.
- Six-agent depth-unit allocation diagnostic: equal depth split held-out mean 1.23830; exact-value oracle allocation held-out mean 1.61737; paired improvement +0.37907, paired root bootstrap 95% CI [+0.35327,+0.40547], positive roots 500/500. This is out-of-sample headroom in depth units only, not G3, because compute is not yet measured in simulations or wall-clock and the oracle uses exact curves.
- Implementation audit: initial outcome-count indexing was reversed relative to the success/failure convention; tests caught it and it was corrected before G1/G3 diagnostics. Full TrackB-local suite now 37 passed (one pytest cache permission warning).
- G1/G3/G4/G5/G6 remain not passed. No confirmatory seeds generated or consumed. Next: v3 posterior-sampled simulation planner, actual simulation-count costing, branching-family stress tests, then repeat G1/G3 diagnostics.


## Arena-Deep v3 planner / G1-G3 update — 30 November 2026
- Implemented `src/triage_b/posterior_sampling_v3.py`: root posterior sampling, full-episode rollout evaluation per candidate action, sampled-model greedy continuation, public-state-only replanning, deterministic state seed mixing, and counters for completed rollouts, simulated transitions, and planner wall-clock.
- Added deterministic branching DAG generator `make_branching_graph_spec` and `expectimax_transition_budget` proxy; added `tests/test_posterior_sampling_v3.py`.
- G1 development diagnostic on 8-project branching graph, H=5, 120 roots × 2 episodes: posterior rollout at 30 rollouts/decision used 108,000 transitions vs depth-2 expectimax 107,040 transition-proxy operations. Reward difference rollout minus expectimax = -0.01225; paired 95% CI [-0.03644, 0.01179]; normalized difference -0.00377; 48/120 roots positive. Planner evaluation wall 0.964s vs expectimax decision computation 0.008s. G1 NOT PASSED.
- At budget 32, posterior rollout vs depth-2 expectimax paired raw difference +0.00115, 95% CI [-0.02500, 0.02715], normalized +0.00035; not close to delta_nec=.02. G1 NOT PASSED.
- G3 development allocator pilot: six agents, 96 rollout total budget, training roots 12 for learned curve and 40 for oracle curve, 40 held-out roots. Equal mean=1.30912; learned allocation [32,8,8,32,8,8] mean=1.36888, gain +0.05976, paired 95% CI [+0.00992,+0.11004], 24/40 roots positive; oracle curve [16,8,32,16,16,8] mean=1.38338, gain +0.07426, CI [+0.02364,+0.12356], 27/40 positive. Actual transitions: equal 57,360; learned 56,388; oracle 57,360. Encouraging but small dev diagnostic, not G3 pass.
- Added `docs/ArenaDeep_v3_planner_G1_G3_report.md`, G1/G3 JSON outputs, baseline fidelity/tuning audit, preliminary power/runtime docs, and `prereg/prereg_v2_status.md` (explicitly not frozen).
- Tests: 41 passed. No confirmatory seeds generated or consumed. G1 not passed; G3 promising pilot only; G4/G5 not passed; G6 blocked. Next: improve rollout search (continuation policy/variance reduction), larger held-out root study with exact transition-cost matching, then baseline fidelity and full runtime/power before any freeze.


## Latest continuation — PSRL planner and G1 benchmark audit (30 November 2026)
- Added a PSRL-style finite-horizon posterior-sampling planner in `src/triage_b/posterior_sampling_v3.py`. It samples the public Beta posterior at each decision, exactly solves the sampled-model finite-horizon MDP, executes the first action, and replans after the real observation. It does not access `theta_star`; it is not BAMCP/MCTS.
- Added `tests/test_psrl_v3.py`; TrackB-local tests: **44 passed** (`pytest -q tests`).
- Development evaluation on the existing 8-project branching graph, 240 common latent-world roots × 2 episodes: B1 mean 1.354760; depth-2 expectimax 1.367698; PSRL 1.361260. Paired PSRL minus expectimax: -0.006438, 95% root-bootstrap CI [-0.023156, 0.010479], 93/240 positive roots. PSRL required 3.451 s planning and 2,502,720 model outcome transitions; it did not pass G1.
- Benchmark-headroom audit: exact Bayes-adaptive value 1.383723 versus depth-2 expectimax measured mean 1.367698 leaves only ~0.00493 normalized headroom under normalizer 3.25, below registered G1 delta 0.02. Thus the existing branching graph cannot reasonably support the registered margin if the measured baseline is representative. Ordinary generated layered DAG tests often had depth-2 expectimax exactly match the exact optimum.
- Added a delayed-reward chain stress family. Exact values: length 4 optimum 1.95 vs depth-2 0 (depth3 solves); length 5 1.925 vs 0 (depth4 solves); length6 1.90 vs 0 (depth5 solves); length7 1.875 vs 0 (depth6 solves). PSRL attained exact policy value on these simple structural fixtures. These are proof-of-mechanism development fixtures, not confirmatory benchmark evidence.
- New audit: `docs/G1_psrl_and_benchmark_headroom_audit_2026-11-30.md`; raw diagnostics in `results/trackB/dev/g1_psrl_sampled_model_dp_v1.json`, `g1_benchmark_headroom_search.json`, and `g1_delayed_chain_psrl_diagnostic.json`.
- G1 remains **not passed**. Recommended next step: freeze a revised benchmark-family specification (random multi-branch delayed-reward DAGs plus ordinary DAG controls) before confirmatory data, validate exact-DP feasibility and baseline-to-oracle headroom, tune on separate development roots, then compute-match by both operation counts and wall-clock. No thresholds changed and no confirmatory roots generated or consumed.
- Test-scope clarification: `pytest -q tests` passes 44 TrackB-local tests. Bare `pytest -q` also collects archived reference tests without original import paths and fails collection; archived sources remain read-only.

## Focused G1/G2 closeout — 30 November 2026
- User directed that work proceed two gates at a time, beginning with G1 and G2. G3–G6 were intentionally left untouched.
- **G1: not passed; closed as no-go for the current testbed/method.** v5 stateful evaluation beat B1 by +0.29335 normalized return (95% CI [0.26551, 0.31955]) but did not beat tuned depth-1 expectimax (improvement -0.00681; 95% CI [-0.02364, 0.00956]). Root-sampled MCTS also failed against expectimax. The Arena-Deep v3 branching comparison did not beat depth-2 expectimax at approximately matched transitions (normalized difference -0.00377; 95% CI [-0.00769, 0.00835]).
- Structural diagnosis: `results/trackB/dev/g2_reference_ladder_v3.json` shows depth-1 expectimax exactly matches Bayes-adaptive DP on g2-low H4 (1.05) and g2-mid H6 (3.18). Increasing depth adds no value. The chosen stateful testbed therefore does not create the computation-necessity gap G1 requires. Existing redesign allowance is exhausted; no more G1 tuning or confirmatory G1 run under this plan.
- **G2: PASSED for the registered exact-small-instance estimator calibration.** Gauss-Jacobi order-64 quadrature matches exact DP within 1e-15; order32-vs64 discrepancy <=2.15e-4. Initial M={16,32,64,128,256} curve (100 reps) motivated tolerance 0.11 reward units at M=256. An independent pre-spec validation block `g2_gate_v2.json` passed: worst RMSE bootstrap upper 95% =0.10854; max closure <5e-16.
- Wrote G2 design v2 into `gate_spec.md` before launching the final independent development block `run_g2_gate_v3.py` (new stream, M=256, 100 reps per instance). Completed and passed: worst RMSE bootstrap upper 95% = 0.10727 (limit 0.11); worst quadrature32-vs64 discrepancy = 0.00021545 (limit 0.0005); maximum closure error = 4.44e-16. Results: `results/trackB/dev/g2_gate_v3.json`.
- Added `docs/G1_G2_closeout_v3.md`, `run_g2_reference_ladder_v3.py`, `run_g2_gate_v3.py`, and supporting results/checkpoints. Two exploratory direct-trajectory/Sobol expansions timed out and are excluded; partial checkpoints retained.
- TrackB-local tests: **44 passed** using `pytest -q -p no:cacheprovider tests`. A recursive pytest over `reference/` fails collection due to absent import paths; this is not a TrackB test failure.
- No confirmatory seeds generated or consumed. P0–P11/Track A remain read-only. G3–G6 not advanced.

- Final focused status: **G1 NOT PASSED / no-go for current testbed; G2 PASSED for exact small-instance estimator calibration only.** G2 does not validate planner-specific R_comp, large-instance reference bias, or external validity. G3–G6 remain unchanged and were not advanced.


## G3/G4 focused closeout — 30 November 2026
- User directed work on G3 and G4, integrating their outcomes with the G1/G2 closeout. All work remained development-only; no confirmatory roots were generated or consumed.
- G3 design v2 was written to `gate_spec.md` before its run. Six heterogeneous Arena-Deep v3 agents, candidate rollout budgets {8,16,32}, total budget 96, 76 feasible allocations, 64 fresh independent roots, and two nested latent-world replications per root. The oracle uses latent theta only to allocate; policy values are exact conditional expectations over episode outcomes.
- G3 PASSED its stated development oracle-headroom criterion: mean normalized regret reduction 0.0146856 vs predeclared delta_head=0.01; paired root-cluster bootstrap 95% CI [0.0125493,0.0168463]; 64/64 roots positive. Raw output `results/trackB/dev/g3_exact_oracle_v2.json`; report `docs/G3_report_v2.md`. This is privileged oracle headroom, not evidence of learned allocator efficacy. Earlier exploratory G3 outputs were not pooled.
- G4 source fidelity audit reviewed primary papers for BMPS (Callaway et al. 2018), dynamic VOC (Sezener & Dayan 2020), IDS (Russo & Van Roy 2018), and BAMCP (Guez et al. 2013). BMPS, dynamic VOC, canonical IDS, and independent BAMCP remain excluded because faithful implementations/correctness checks are absent; no proxy is mislabelled as one of these methods.
- G4 restricted core tuning audit used 16 fresh tune roots and 16 separate held-out roots, three candidate configurations each for expectimax and posterior rollout, B1 fixed, common exact conditional normalized metric, and 120-second per-method tuning cap. Selected expectimax depth 3 and posterior rollout M=32. Held-out mean normalized returns: B1 0.404130, expectimax 0.409257, posterior rollout 0.398484. See `results/trackB/dev/g4_tuning_parity_v2.json` and `docs/tuning_audit_v4.md`.
- G4 overall remains NOT PASSED for the full master-plan comparator suite. Restricted core parity is audited, but the four named literature baselines remain excluded and disclosed in `docs/baseline_fidelity_v4.md`.
- Added `src/triage_b/allocator_v2.py`, `scripts/run_g3_exact_oracle_v2.py`, `scripts/run_g4_tuning_parity_v2.py`, and `tests/test_allocator_v2.py`.
- Current gate matrix: G1 NOT PASSED (closed no-go for current testbed/method); G2 PASSED (exact small-instance calibration only); G3 PASSED (development oracle headroom only); G4 NOT PASSED (full named-baseline parity); G5 not run; G6 blocked.
- TrackB-local tests after G3/G4 additions: **47 passed** (`PYTHONPATH=src:. pytest -q -p no:cacheprovider tests`).
- Integrated status: `docs/G1_G4_integrated_gate_status.md`.
