# AETHER v9.34 — Resource accounting, Monte Carlo policy, and power gate

**Parent:** v9.33 BMPS Monte Carlo stability sensitivity  
**Active branch:** `current/v6.2`  
**Classification:** prospective protocol addendum; no confirmatory execution  
**Status:** design rules specified; Stage 2 remains blocked.

## 1. Purpose and boundary

This addendum closes design ambiguities exposed by v9.33 and the existing phase-instrumented paired runner. It does not claim that unavailable measurements have been obtained. It does not mint seeds, run held-out comparisons, or authorize Stage 3.

The v9.21 paired runner measures per-method inference/environment/scoring phase wall time, but its process CPU and end-to-end wall time cover the paired process. Those shared quantities must not be attributed to either method. RSS, GPU memory, and some native draw counts remain unavailable unless directly instrumented. The current runner is therefore suitable for development diagnostics, not a completed resource-parity claim.

## 2. Resource accounting rules

Every comparison record must preserve a resource vector, not a scalarized compute score:

- algorithm-native work with method-specific unit and exact counter definition;
- computation actions / posterior updates / model evaluations;
- training, tuning, validation, held-out inference, environment, scoring, and logging time separately;
- whole-pipeline wall time and process CPU time with measurement scope explicitly stated;
- peak RSS and GPU memory only when directly measured; otherwise `null` plus a reason;
- hardware, OS, Python, dependency, source, configuration, and seed-manifest fingerprints.

**Attribution rule:** a process-level measurement spanning two sequentially executed methods is a paired-pipeline measurement. It cannot be divided, copied, or apportioned to the methods. To claim per-method CPU/RSS, execute each method in an isolated child process with identical resource limits and capture process-tree usage. If isolation is unavailable, report shared-pair CPU/wall metrics separately and mark per-method CPU/RSS unavailable.

**Required reporting panels:** (A) equal native-work caps with native counters visible; (B) equal wall-clock caps on the same machine and software image; (C) unconstrained quality-versus-resource curves. Joint-cap claims are prohibited unless every included dimension is directly measured for every method. No cross-machine timing generalization without at least two machines and repeated runs.

**Warm-up/repetition:** predeclare warm-up count and timed repetitions; report every repetition and robust summaries. Do not discard slow runs post hoc. Record clock source/resolution and timeout/termination events. Training/tuning costs remain included in total lifecycle cost even when inference-only panels are also reported.

## 3. Monte Carlo decision-estimation policy

The v9.33 grid is development-only and shows persistent arm-identity instability in near-tied states even at 8,192 samples. It does not justify a universal fixed sample count or an outcome-selected adaptive stopping rule.

For the prospective protocol:

1. Predeclare a candidate sample ladder `{512, 2048, 8192}` and a hard ceiling of 8192 draws per decision for the first confirmatory design; this is a resource ceiling proposal, not a validated optimal setting.
2. Use common random numbers across compared MC-based estimators only where the coupling preserves each estimator's marginal distribution. Keep policy-decision, environment, latent-world, and evaluation streams separate.
3. At each decision, report the full action-value vector, selected action, top-two value margin, draw count, and Monte Carlo standard error where estimable.
4. If the predeclared stability criterion is not met by the ceiling, mark the decision `unresolved_near_tie`; do not silently force a stable label or increase samples beyond the cap.
5. Report decision stability separately for STOP/COMPUTE and arm identity. Arm disagreement in a symmetric posterior is not automatically a decision-quality failure; it must be interpreted with value regret / action-equivalence tolerance.
6. Select and freeze the actual ladder, stopping threshold, equivalence tolerance, and seed coupling using development-only data before any confirmatory outcomes are generated.

The v9.33 dominant-action frequency is a finite-replicate diagnostic, not a confidence guarantee. No 0.90 threshold is adopted as a universal scientific acceptance criterion by this addendum.

## 4. Sample-size and power rules

### BMPS panel

The protocol's 2,000 paired held-out episodes per arm-count/cost condition remains a provisional replication target, not a demonstrated adequate sample size. Before seed generation, perform a blinded variance-only feasibility check using development data that are disjoint from all confirmatory seeds. Freeze the minimum practically relevant paired effect `delta_min`, target power (default planning target 0.80), two-sided family alpha (0.05), paired unit, and multiplicity family. Calculate N from paired-difference variance; include a conservative allowance for uncertainty in that variance. N may be increased before confirmatory seed generation, never reduced after inspecting confirmatory outcomes.

For a paired mean contrast, the planning approximation is `N ≈ ((z_(1-alpha*/2) + z_(1-beta)) * sigma_d / delta_min)^2`, where `sigma_d` is the SD of paired differences and `alpha*` is the prespecified per-contrast planning alpha after the chosen multiplicity strategy. The final N must be rounded up and validated by simulation or an appropriate exact/robust method for the actual estimator and missingness/timeout behavior. Do not plug in a variance estimate unless its source and split are recorded.

### Track B panel

Track B sample size remains blocked until an independently rooted development variance estimate and a defensible `delta_min` are documented. The historical 64-root contrast remains exploratory and cannot serve as confirmatory evidence. Use paired independent task roots, not within-root queries, as the independent unit.

### No unsupported numerical claim

This increment does not calculate a final N because the record inspected here does not provide a frozen `delta_min` and eligible blinded variance estimate for both panels. Any numeric N beyond the existing BMPS provisional 2,000 would be invented.

## 5. Freeze checklist update

| Gate | Status after v9.34 |
|---|---|
| Resource vector and attribution rules | Specified; implementation parity still blocked |
| MC sample ceiling and unresolved-tie handling | Proposed; threshold/equivalence tolerance still needs development calibration and freeze |
| BMPS power calculation | Blocked: `delta_min` and eligible blinded variance estimate not frozen |
| Track B power calculation | Blocked: independent-root variance and `delta_min` not established |
| Archive-wide seed inventory/disjointness | Not run in this increment; still blocked |
| Independent source/statistical review | Pending |
| Confirmatory execution authorization | Not granted |

**Decision:** `STAGE_2_DESIGN_RULES_EXTENDED_BUT_NOT_FROZEN`. No confirmatory seeds or runs are authorized.

## 6. Next required work

1. Implement isolated per-method resource measurement and test that shared-process metrics cannot be misattributed.
2. Complete an archive-wide seed-source inventory, classify every discovered seed as development/training/validation/test/unknown, and resolve ambiguous sources.
3. Establish development-only paired variance and minimum practically relevant effects for both panels; then calculate and independently review sample sizes.
4. Freeze the MC equivalence/stability criterion and analysis code hashes.
5. Obtain independent semantic/statistical review and explicit user authorization before confirmatory seed generation.
