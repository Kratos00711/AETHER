> **Historical status note (28 Nov 2026):** This Phase 0 report is a snapshot dated 27 Nov 2026. Its statement that P1 had not started was correct at that time and is superseded by `docs/PROJECT_STATUS_AS_OF_2026-11-28.md`.

# TRIAGE — Phase 0 final research and engineering report

**Release date:** 27 November 2026  
**Runtime validated:** CPython 3.13.5  
**Research status:** Phase 0 working review complete; external review/alert actions remain outstanding; P1 is not started.

## Executive decision

**Conditional GO for a narrowly scoped validation study; no novelty claim is established.** The literature contains direct predecessors for each broad component: value of computation in MCTS, metareasoning for planning, knowledge gradient, EVPI estimation, information-directed sampling, Bayes-adaptive MCTS, Bayesian opponent-aware Monte Carlo planning, multi-agent metareasoning, and limited-compute tree allocation.

The strongest research hypothesis worth testing is whether a carefully defined opponent-model EVPI / finite-computation selection-regret decomposition can be estimated accurately and used to improve shared simulation allocation across independent agents. PROBE is high-overlap and must be treated as an experimental comparator/ablation until it beats IDS, BAMCP and opponent-aware planning under matched settings.

The documented Phase 0 claim chart now has five distinct main-text-reviewed papers for each of C1–C6. That satisfies the master plan's stated five-nearest-papers-per-claim gate at the documented main-text level. This is not a systematic review of all venues and citations; account-based alerts and independent red-team review remain external actions.

## 1. What overlaps with prior work

| Claim | Audit verdict | Main overlap | Defensible difference to test |
|---|---|---|---|
| C1 CRR | PARTIAL | Value-of-computation, metareasoning and EVPI are established. | The exact ratio may be useful as a diagnostic only if its numerator/denominator are cleanly estimable and distinct from known VOC/EVPI quantities. |
| C2 joint estimator | OVERLAP / PARTIAL | Partial-EVPI estimators and nested Monte Carlo bias are established. | Any contribution must be an empirically superior, validated joint estimator of model EVPI and algorithmic action-selection loss in the same planning table. |
| C3 THINK | PARTIAL | MCTS value of computation, KG, learned planning budgets and anytime certificates already address when/how much to think. | A decomposition-aware rule must improve quality-cost trade-offs beyond those baselines because it distinguishes model uncertainty from finite selection error. |
| C4 shared allocator | PARTIAL | Multi-agent metareasoning and within-tree/ensemble simulation allocation are established. | The studied unit must be independent agents with separate opponent posteriors and asynchronous deadlines, not nodes/trees inside one planner. |
| C5 PROBE | HIGH OVERLAP | IDS, BAMCP, active sensing and Bayesian opponent-model planning already cover the broad idea. | Only a narrow reuse-weighted EVPI trigger from a validated common estimator might remain distinguishable; compare directly and be prepared to drop C5. |
| C6 predictive index | PARTIAL | State-dependent planning gates and dynamic resource allocation are prior work. | Test whether pilot CRR predicts held-out savings beyond entropy, action-gap, uncertainty and learned-gate baselines. |

The chart has five distinct references per claim. Each row identifies the nearest work, what overlaps, what differs, the review depth and date. Supplemental references and the acronym collision are recorded separately.

## 2. Nearest-work findings

### Computation and stopping

Sezener and Dayan explicitly study static and dynamic values of computation in MCTS, including how additional computation affects eventual action quality. Lin et al. formalize the value/cost of additional thinking in planning under uncertainty. Frazier et al. develop the knowledge-gradient policy for sequential information collection. Barenboim and Indelman (published in *Artificial Intelligence* in January 2026) derive anytime deterministic guarantees for online POMDP planning. These are mandatory comparators for THINK; adaptive thinking by itself is not a differentiator. [R02, R03, R04, R23]

### EVPI estimation

Brennan et al. show that nested Monte Carlo partial-EVPI estimation involves nested expectations and that maxima of Monte Carlo estimates can be upward biased; their analysis also studies correlated inputs and nonlinearities. Oakley et al. analyze inner/outer sample-size choices and estimator errors. Strong and Oakley provide an alternative single-parameter partial-EVPI estimator. Therefore a split-sample estimator cannot be presented as automatically unbiased or new: TRIAGE must compare alternatives against exact T1 truth and report bias, RMSE, interval coverage and failure rates. [R13, R14, R15]

### Probe and opponent modelling

Russo and Van Roy's IDS directly trades off expected regret against information. BAMCP uses posterior samples of unknown models inside Monte Carlo tree search. Kim and Kim model opponent actions in fighting-game MCTS; Uriarte and Ontañón use probabilistic models to guide MCTS in StarCraft. Most importantly, the NeurIPS 2025 paper *Planning with Quantized Opponent Models* maintains Bayesian beliefs over opponent types and integrates them into Monte Carlo planning with focused exploration. C5 is therefore high-overlap. [R06, R07, R08, R09, R10]

### Shared compute and allocation

The multi-agent metareasoning survey covers resource-allocation questions across agents; Carrillo et al. study communication-aware metareasoning for decentralized task allocation. Li's 2019 CDC paper allocates limited computation within MCTS nodes, and Kowalski et al. (2026 preprint) dynamically allocate simulation resources across determinization trees inside an MCTS ensemble. These are not identical to one common scheduler for independent agents with different opponent posteriors, but they mean the allocator's novelty cannot be claimed from “shared compute” alone. [R17, R18, R24, R20]

### Name collision

A 2026 arXiv preprint uses the TRIAGE acronym for prospective metacognitive control in LLMs. Its technical domain differs, but the name is ambiguous in search and should be treated as an internal codename until a public name is chosen. [R22]

## 3. Correct mathematical target before implementation

Fix a root state, a posterior over opponent models `theta`, a common continuation policy `pi`, and root action set `A`. Let `Q_a(theta)` be expected return from root action `a` followed by `pi` under model `theta`.

`Qbar[a] = E_theta[Q_a(theta)]`

`a_B = argmax_a Qbar[a]`

`EVPI_theta = E_theta[max_a Q_a(theta)] - max_a E_theta[Q_a(theta)] >= 0`

For one chosen action `a_c`:

`R_comp(a_c) = max_a Qbar[a] - Qbar[a_c] >= 0`

Then the clairvoyant regret identity is:

`E_theta[max_a Q_a(theta)] - Qbar[a_c] = EVPI_theta + R_comp(a_c)`.

This identity is an accounting decomposition under the stated fixed continuation policy. It is elementary decision theory, not a research contribution in itself.

For a randomized finite-compute planner `A` returning `ahat`, use as the decision-quality target:

`R_comp^A = max_a Qbar[a] - E_A[Qbar[ahat]]`.

The master plan's proposed Gaussian proxy `E[max_a Qhat_a] - E[Qhat_argmax Qbar]` is not accepted as ground truth. In a tie with true `Qbar=[0,0]`, the selected-action loss is exactly zero while the noisy-maximum expression has positive optimism (`1/sqrt(pi)` for two independent unit-normal noises). The estimator must be tested against the correct action-selection target using exact values or independent repeated planner/evaluation runs.

Additional safeguards:

- Track posterior integration error (finite number of sampled `theta`) separately from within-model rollout error.
- Preserve covariance between action values when common random numbers are used.
- Do not label a split-sample EVPI estimate unbiased without exact-oracle validation.
- CRR is undefined when both terms are zero; do not silently clip negative estimates.
- Keep root-action selection regret under a fixed continuation policy separate from full-episode regret against the exact Bayes-optimal dynamic policy.
- The scalar absolute-gap KG form is retained only under its scalar Gaussian update assumptions; validate against exact T1 one-step expected improvement under the actual covariance structure.
- Probe likelihood must be conditional on the chosen probe action and state: `P(observation | state, probe_action, theta)`.

These are design recommendations, not protocol changes. Owner approval is required before P1.

## 4. T1 model ambiguity and candidate resolution

The master plan mixes contextual Dirichlet response rows and a discrete latent opponent-type library. Those are distinct belief models and imply different exact dynamic programs. Candidate simplification: use three response contexts indexed by the agent's current action; each has an independent Dirichlet categorical row over three opponent actions; the opponent response is sampled from the selected row and only that row is updated. This makes the information-gathering action affect the observation distribution. Defer latent opponent types to a later extension.

The cyclic payoff matrix, symmetric prior and horizons in `configs/t1_proposal.yaml` are only provisional. A simple combinatorial upper bound at H=8 gives 24,310 count vectors over nine response counts; including three possible previous-agent-action values yields at most 72,930 crude state tuples. This is a state-count bound, not a demonstrated runtime. P1 must enumerate reachable states, cross-check brute force against DP on tiny horizons, and measure actual solve time.

## 5. Python 3.13.5 engineering release

The user explicitly asked to do Phase 0 in Python 3.13.5, overriding the source plan's Python 3.11 default. The repository metadata, `.python-version`, CI workflow and local test suite now target Python 3.13.5. `requirements-py313.lock` is a fully version-pinned Linux x86_64 CPython 3.13.5 dependency closure for core, test and build packages. It is not hash-locked or cross-platform; `uv.lock` was not emitted because the container resolver could not fetch uncached index metadata. The package does not claim a portable hermetic build.

## 6. Experimental plan preserved, not frozen

H1–H5 and the source plan's metrics remain as draft. No dev/test seed lists have been generated; no test seeds have been touched. `delta`, `epsilon`, exact payoff/prior/horizon, sample sizes and exclusion rules remain unspecified/unapproved. No test data is used for tuning.

## 7. External actions still needed

- Import or activate prepared arXiv RSS/OPML feeds and create Semantic Scholar alerts while signed into the researcher's own account. No credentials were supplied and no account action is claimed.
- Obtain an independent prior-art red-team review from a faculty member or senior researcher. A request template with six focused questions is included; it has not been sent or answered.
- Re-run the query families within seven days before submission and after any major method change. Literature freshness cannot be guaranteed indefinitely.
- Choose a public name after deciding whether the acronym collision is acceptable.

The first-pass searches used indexed web queries and primary source portals. Targeted queries were also issued for Google Scholar, Semantic Scholar, DBLP, ACM DL, IEEE Xplore and arXiv. Results surfaced for some sources, but a site-filtered web query is not the same as a manually authenticated, exhaustive database session. Result counts are not claimed where the search interface did not expose them.

## 8. Test evidence

The release tests check artefact presence, six claim rows with five distinct references, source-review documentation, dependency/config consistency, package version/runtime consistency, mathematical identities and counterexamples, T1 candidate status, and archive integrity. These are not tests of a TRIAGE algorithm. No empirical results exist.

## 9. Phase 0 verdict

**Completed:** six-claim chart with five main-text-reviewed references each; first-pass literature query/reading logs; T1 ambiguity analysis; estimator/uncertainty risk analysis; draft preregistration; Python 3.13.5 scaffold, pinned environment, CI configuration and reproducibility checks; alert feeds and reviewer template prepared.

**Not claimable as complete:** account-based alerts, independent red-team review, exhaustive authenticated database searches or an enduring guarantee that no newer paper exists. These require outside account/person/time actions.

**P1 is not started.** Do not implement T1 until the owner resolves the approval list below.

## 10. Owner approval list before P1

1. Approve or revise T1's primary representation: three contextual Dirichlet rows indexed by the agent's own selected action; latent opponent types deferred.
2. Approve or revise the finite-compute selection-regret target `R_comp^A = max Qbar - E_A[Qbar[ahat]]`; retire the noisy-maximum proxy as ground truth.
3. Approve the estimator validation plan: exact T1 oracle, repeated independent finite-budget decisions, independent action-value evaluation, split/cross-fit and nested baselines.
4. Approve separate accounting for posterior Monte Carlo integration error and within-model rollout error, with covariance retained for paired action values.
5. Approve the scalar KG assumptions and exact one-step T1 validation; retain the master-plan absolute-gap expression only where its assumptions hold.
6. Approve the candidate payoff matrix, prior, context and response semantics, horizon candidates and exact-oracle objective.
7. Confirm that root-decision selection loss and full-episode Bayes-optimal regret are reported separately.
8. After dev-only pilot, set `delta`, specify `epsilon`, sample-size and exclusion rules; freeze these before any test seeds are accessed.
9. Decide whether TRIAGE remains an internal codename or a distinct public name is selected.

Until approvals 1–7 are resolved, P1 implementation is blocked. P8–P11 seed freezing, experiments and final paper stages are much later and cannot be completed in Phase 0.
