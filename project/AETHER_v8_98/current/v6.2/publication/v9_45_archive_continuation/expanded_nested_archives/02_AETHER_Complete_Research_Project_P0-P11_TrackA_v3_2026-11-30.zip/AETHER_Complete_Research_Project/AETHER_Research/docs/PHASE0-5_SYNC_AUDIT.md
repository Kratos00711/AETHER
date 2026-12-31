# Historical snapshot — AETHER P0–P5 integration and synchronization audit

Superseded by `docs/PHASE0-6_SYNC_AUDIT.md`; this document records the audited P0–P5 state before P6 was implemented.

**Audit date:** 28 November 2026  
**Project:** AETHER  
**Framework under study:** TRIAGE — Think, Probe, or Act  
**Authoritative plan:** `source/TRIAGE_Master_Plan_v1.md`

## 1. Project identity and source of truth

AETHER is the repository/research-project name. TRIAGE is the decision
framework described by the master plan. The historical T1 implementation
continues to live under `src/aether/`; official TRIAGE modules live under
`src/triage/`. The master plan has not been rewritten or silently replaced.

## 2. Phase map

| Phase | Official responsibility | Current implementation |
|---|---|---|
| P0 | Setup, environment lock, novelty v1, preregistration draft | Preserved and integrity-checked |
| P1 | T1 repeated game and exact Bayes oracle | Preserved |
| P2 | Posterior model, rollout table, EVPI, computational regret, KG | Preserved |
| P3 | Arena-N and B0–B7 baselines | Official Arena-N implementation |
| P4 | Decomposition-aware THINK router | Official P4 router |
| P5 | Global multi-agent shared-budget allocator | Implemented in this revision |
| P6 | PROBE and ESS fallback | Not started |

The earlier T1 multi-step estimator validation and statistical calibration
remain supporting studies. They are not substituted for official P3/P4.

## 3. Cross-phase interface synchronization

### P2 → P3
P2's T1 estimators remain a distinct validation testbed. P3 Arena-N uses its
own six-context/five-response Dirichlet opponent model, appropriate to the
Arena-N action space. No T1 posterior array is incorrectly passed into the
Arena-N planner.

### P3 → P4
P4 consumes `ArenaN` legal actions and `DirichletOpponentModel` beliefs. The
posterior model is updated only with actual environment observations after an
agent acts. Internal planner simulations do not mutate the real posterior.

### P4 → P5
P5 uses the P4 public `best_think_batch_action` API, P4
`estimate_decomposition`, and the same CRR-discounted KG/VOC index. It does not
invent a second allocation score. The P4 API accepts current rollout-value
estimates and per-action sample counts so the allocator can recompute an
agent's index after every allocated batch.

### P5 → P6
P5 returns an ACT decision for each agent. PROBE is explicitly deferred to P6;
the P5 code does not claim to implement information-gathering actions or ESS
fallback prematurely.

## 4. Global allocator contract

- Hard tick budget is expressed in indivisible simulation batches.
- Minimum batches are assigned by descending urgency, then earliest deadline,
  then stable agent ID.
- Agents not receiving a minimum batch use a legal cached action or
  posterior-predictive greedy action; every such fallback is recorded.
- Remaining batches use a max-heap of CRR-discounted P4 THINK indices.
- Each batch updates rollout estimates/counts, then recomputes the selected
  agent's index before reinsertion.
- Cost-penalised mode continues only while the selected index exceeds
  `lambda_c`; budget-constrained mode spends every available full batch even
  when a sampled index is zero.
- Equal split, entropy proportional, per-agent adaptive equal share/local VOC,
  and round-robin baselines are implemented.
- No partial batch is started and no agent is silently omitted from the result.

## 5. Experiment and evidence

The original two-seed/three-tick pilot is retained as a historical diagnostic
only. It is superseded by the sustained P5 development study documented in
`docs/phase5/PHASE5_FINAL_AUDIT.md` and
`results/phase5/PHASE5_SUSTAINED_VALIDATION_REPORT.md`.

The final homogeneous sustained study uses 30 decision epochs per run and
exact equal simulation budgets across methods. The primary global-vs-equal
comparison uses 30, 30, 117, and 40 paired development seeds at N={4,16,64,256};
secondary baselines use paired subsets where noted. A separate 30-seed-per-N
equal-allocator-compute-time study is reported independently. All seed lists,
chunk checksums, source hashes, confidence intervals, paired effect sizes,
and per-N results are recorded in the phase5 results directory.

Frozen test seeds were not used. The preregistration remains a draft, so the
results are development evidence rather than confirmatory findings. The
original relative precision target remains unmet at N=4 and N=16. An approved
secondary absolute precision reanalysis (normalized by the 7-point Arena-N
payoff range, 95% paired CI half-width <= 0.01) passes at all four N values;
N=4 nevertheless remains inconclusive because its interval includes zero.
See `results/phase5/P5_PRECISION_REANALYSIS.md`.

## 6. Validation

The final P5 revision adds or exercises:
- deterministic allocator behavior and seed hierarchy checks (including 117
  scenario seeds in the N=64 regime);
- hard-budget and exact batch-accounting tests;
- urgency/deadline ordering and explicit fallback tests;
- all four allocation baseline tests;
- Arena-N integration and sustained P5 runner smoke tests;
- P4 index API compatibility and dynamic CRR refresh checks;
- independent aggregation validation for exact paired seed coverage,
  duplicate records, source/config hashes, and exact simulation budgets;
- P5 decision-log exposure of raw EVPI and CRR edge-case status;
- separate equal-allocator-compute-time result aggregation.

Fresh full-suite, Phase 0 integrity, runtime-lock, compileall, and clean archive
results are recorded in `TEST_RESULTS.txt`.

## 7. Boundaries

- Passing unit/integration tests proves implementation consistency, not
  scientific superiority.
- The old two-seed pilot is historical and excluded from the sustained study.
- N=4 and N=16 have not met the original relative precision target. The
  separately approved absolute precision rule passes on existing intervals;
  N=4 remains inconclusive and no confirmatory claim is implied.
- Equal-wall-clock results time allocator calls only, excluding environment
  stepping and logging; they are machine-specific throughput diagnostics.
- No novelty claim is made.
- P6 PROBE is not implemented.


## 8. Current phase-gate status

| Phase | Engineering / implementation | Research acceptance interpretation |
|---|---|---|
| P0 | Local artifact, claim-chart and environment checks pass | Account-based alerts and independent red-team review remain external. No novelty claim. |
| P1 | Approved T1 specification; exact DP solvers agree at H=4, 6, 8 | Gate passes for the approved contextual-Dirichlet T1 scope. |
| P2 | Posterior/estimator diagnostics, shared CRR convention and tests exist | H1 still lacks a pre-approved numerical estimator-error tolerance; do not call the full H1 gate formally passed. |
| P3 | Arena-N/B0–B7 plus 96 policy-state cells and 360 paired oracle trajectories | Exact oracle is decision-relevant in all 86 action-disagreement cells; ties are reported. Learned-predictor generalisation and frozen policy/session split remain open. |
| P4 | THINK router, both modes, shared CRR semantics, exact small-batch KG reference and controlled ablations | Functional gate passes; reward-superiority over B5/B6 does not. CRR/λ trade-off is better characterized but not frozen. |
| P5 | Global heap, four baselines, exact-budget sustained study, wall-clock study, precision reanalysis and optional exact-KG path | Engineering gate passes. H3 is partially supported; N=4 is inconclusive, growth with N is not established, and global does not reliably beat local adaptive allocation. Historical MC32 KG noise is documented. |

The dated status snapshot in Section 15 of the master plan is from 27 November
2026 and is preserved unchanged. The current implementation status is recorded
in `docs/PROJECT_STATUS_AS_OF_2026-11-28.md`.

## 9. Cross-phase design issues and decisions

1. **CRR edge semantics — resolved.** Owner-approved convention is implemented
   by the shared P2 `crr_diagnostics` helper and consumed by P4/P5: preserve
   raw EVPI, clip only operational EVPI, reject negative computational regret,
   and flag the zero/zero fallback. See `docs/DECISION_RECORD_2026-11-28.md`.
2. **KG implementation variant — operationally selected, validation scoped.**
   Monte-Carlo posterior-predictive one-batch sample-mean expected improvement
   is canonical for Arena-N. Exact enumeration validates the same finite-batch
   estimator for batch sizes <=6. It is not equivalent by assertion to the
   Gaussian closed-form expression or to a full Bayesian posterior-update KG.
   See the P4 development report.
3. **EVPI split-sample scope remains limited.** T1/P4 compute exact conditional
   action values for each sampled opponent model, so two-half replication is
   not an independent bias correction. If noisy Q estimates enter EVPI, use
   cross-fitting or another validated bias-control method.
4. **P3 relevance broadened, but not fully generalized.** The follow-on
   experiment covers 96 policy-state cells and 360 paired trajectories. All 86
   cells where oracle and uniform choose different actions favour the oracle;
   ten cells are ties. The mixed-stochastic policy's trajectory reward CI
   crosses zero. This is exact synthetic-policy oracle evidence, not learned-
   model generalisation or real-game transfer evidence.
5. **P4 reward/compute trade-off better characterized, not passed.** The
   original budget-constrained pilot did not isolate CRR magnitude because any
   positive multiplier leaves the positivity stop rule unchanged. A corrected
   cost-penalised development ablation finds the no-CRR variant worse than the
   CRR-MC reference after Holm adjustment; exact and MC KG have similar observed
   performance; λ sensitivity remains inconclusive. P4 superiority over B5/B6
   is not established.
6. **P5 deadline pressure is not stressed in the sustained main study.** The
   runner gives the environment a service limit of N and the simulation budget
   covers at least one minimum batch for every agent. Deadline fallback is
   exercised by forced-overload tests, not by a deadline-stress experiment.
7. **P5 timing is allocator-only.** The wall-clock study excludes environment
   stepping and logging, so it cannot support end-to-end latency claims.
8. **P5 precision — decision recorded.** The original 10%-of-effect relative
   target remains unmet at N=4/N=16. The approved secondary absolute target of
   0.01 normalized regret units (CI half-width, normalized by payoff range 7)
   passes at all N on existing paired intervals. N=4 remains inconclusive.
9. **P5 KG Monte-Carlo noise.** Exact-vs-MC calibration indicates that 32 MC
   samples at batch size four have MAE 0.0494 and 74.4% exact-best-action
   agreement in the calibration grid. Historical P5 results are retained as
   MC32 results; they are not silently upgraded to exact-KG evidence. A future
   sensitivity run should vary MC samples or use exact small-batch KG.
10. **P5 KG estimator sensitivity.** A small N=4 paired allocator pilot
    compares MC32 with exact batch-size-four KG. It finds no reliable regret
    difference at five seeds per policy, while exact enumeration is about 33×
    slower. MC128/256 and larger-N sensitivity remain open.
11. **P5 source provenance.** The exact fixed-budget source/config snapshot is
    now retained and hash-verified under `archive/phase5_source_snapshot/`.
    The exact source file matching the historical equal-wall-clock runner hash
    was not retained in the original artifacts; immutable wall-clock chunks and
    their recorded hash remain available for aggregation, but exact execution
    source reconstruction is limited.

## 10. Audit conclusion

P0–P5 are synchronized at the repository/interface level: the preserved master
plan matches the supplied source file byte-for-byte; official phase mapping is
corrected; the P3→P4→P5 interfaces are exercised by tests; the P5 aggregate
uses homogeneous source/config hashes and exact paired simulation budgets;
and the approved CRR/KG conventions are implemented across P2/P4/P5.

They are **not all research-gate complete**. P2's H1 tolerance was never
pre-approved; P3 still lacks learned-predictor generalisation and a frozen
policy/session split; P4 superiority over B5/B6 is not established; P5 H3 is
only partially supported and MC32 KG noise is material. These are explicit
scientific limitations, not hidden software failures. P6 and preregistration
freeze remain future work; no test seeds have been used.
