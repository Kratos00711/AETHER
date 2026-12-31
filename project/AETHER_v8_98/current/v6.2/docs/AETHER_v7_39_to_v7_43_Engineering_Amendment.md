# AETHER v7.39–v7.43 Engineering Amendment

**Active line:** `current/v6.2`  
**Parent checkpoint:** v7.38  
**Release checkpoint:** v7.43  
**Purpose:** trace portability, instrumentation diagnostics, comparator fidelity classification, explicit budget/objective contracts, and reproducibility-package readiness.  
**Scientific status:** no gate promotions; no confirmatory runs or seeds; Track B v4 remains frozen.

## v7.39 — Phase trace archive and aggregation identity

Added `phase_trace_archive_v739.py` with a versioned JSON envelope, deterministic event digest, strict event reconstruction, contiguous invocation indices, non-overlap/order checks, process/clock identity checks, expected run/method identity checks, and aggregation-boundary identity validation. Archives can be serialized canonically and independently revalidated after transfer.

The archive validates trace integrity and identity; it does not prove that instrumentation callbacks fully enclose every algorithmic operation, that process CPU accounts for child processes, or that the trace is a faithful scientific description of algorithm work. A source-record digest is optional and must be supplied by the caller; this helper does not infer it from an unrelated ResourceRecord.

## v7.40 — Instrumentation overhead and clock diagnostics

Added `instrumentation_overhead_v740.py`. It reports clock properties, observed positive/zero deltas, direct callback time, clock-wrapped callback time, paired incremental overhead, and timer-pair cost. Measurement order alternates by batch to reduce systematic ordering bias.

These are environment-specific diagnostics. They are not transferable calibration constants, do not authorize subtracting an overhead estimate from reported runtime, and do not replace end-to-end timing. Workload, interpreter, hardware, scheduler, and background load can change the result. No scientific experiment is run by the diagnostic.

## v7.41 — Comparator source-to-implementation fidelity review

Added `comparator_fidelity_v741.py` and `diagnostics/COMPARATOR_FIDELITY_REGISTRY_v741.json`. The review maps current implementation files to the canonical source family and explicitly records the supported core, material deviations, admissible claim, and blocked claim.

| Family | Current bounded classification | Main limitation |
|---|---|---|
| BMPS | Restricted Beta-Bernoulli BMPS task with declared protocol variants | Not a full reproduction of every BMPS domain/settings; shortlist budget interpretation and BO settings are explicit variants |
| Dynamic VOC | Restricted Gaussian-tree dynamic-VOC variant | Not a general metalevel MDP or general computation graph |
| IDS | Bayesian IDS structure with Monte Carlo estimation | Independent Beta-Bernoulli setting; Monte Carlo is the default path |
| V-IDS | Variance-information proxy variant | Not the mutual-information IDS objective |
| KG | Exact one-step Beta-Bernoulli KG | Not correlated-normal KG or a multi-step optimal policy |
| BAMCP | Root-sampled BA-UCT core with fixed rollout | Restricted Arena/Chain domains; no online rollout learning; full paper feature parity is not claimed |

The IDS source defines the randomized two-point mixture objective; the current implementation estimates posterior quantities by Monte Carlo and has a separate deterministic quadrature reference. KG is exact for its one-step independent Beta-Bernoulli index. The BAMCP implementation samples a posterior model once per simulation, holds it fixed along the trajectory, and searches the Bayes-adaptive history tree with UCT, but its fixed B1 rollout and restricted environments remain material limitations.

**Eligibility decision:** this review does not certify a single universal leaderboard. Methods are eligible only in the task/objective for which their assumptions apply, with the role-specific limits above disclosed. A source-to-code review is not an independent expert audit and does not satisfy G4 by itself.

## v7.42 — Objective and budget contracts

Added `budget_objective_contract_v742.py`:

- `ObjectiveSpec` matches objective ID, outcome field, direction, evaluation unit, aggregation, terminal decision rule, and test-seed manifest digest.
- `WorkConversionModel` binds conversion factors to a calibration-manifest digest, hardware fingerprint, and workload fingerprint.
- `BudgetEvidence` preserves native work, optional converted work, and measured wall-clock as separate quantities.
- Pairwise checks fail closed on objective mismatch, missing conversions, uncalibrated units, workload/hardware mismatch, or unequal budgets.

Native counters remain method-specific and are never silently summed or relabeled. Converted work is admissible only under a declared, versioned calibration model; a calibration model is not currently supplied as empirical evidence. Wall-clock evidence remains separate and hardware/method bound. Equal simulation and equal wall-clock are distinct comparison regimes, not interchangeable normalizations.

## v7.43 — Reproducibility package audit

Added `reproducibility_package_audit_v743.py`, a deterministic path-presence/readiness audit and JSON report. It records G0–G6 exactly as still open/not passed and never changes gate state. The report distinguishes a draft preregistration, engineering schemas, internal comparator review, stale parent manifests, and missing confirmatory artifacts.

The audit reports that the preregistration package is **not complete**: the current v6 preregistration is explicitly a draft; numerical thresholds are not frozen; no confirmatory seed manifest has been generated; the objective/budget module is an engineering schema rather than a frozen protocol; current release hashes and a release-specific reproduction runbook are outstanding; and independent comparator review is absent. This is a finding, not an invitation to generate confirmatory seeds before G0–G5 pass.

## Validation and limitations

- New focused tests cover trace tampering/identity, overhead diagnostic shape, fidelity-registry completeness, objective and budget mismatch, and audit non-promotion behavior: 12 passed.
- Full partitioned coverage: 742 passed (633 ordinary + 108 process/spawn-sensitive + 1 preserved Track B v4 claim audit), 0 failed, 0 skipped; one existing sklearn convergence warning. See `diagnostics/TEST_VALIDATION_v7_43.md`.
- No benchmark or confirmatory scientific run was launched.
- The fidelity classifications are internal engineering judgments based on the checked source files and cited canonical literature; independent human review remains outstanding.
- The audit is not an external reproducibility certification.
- Existing frozen Track B v4 results and all historical P0–P11 / Track A / earlier Track B materials remain unchanged.

## Canonical literature used for the bounded review

- Callaway, F., Gul, S., Krueger, P. M., Griffiths, T. L., & Lieder, F. (2018). *Learning to select computations*. UAI. https://arxiv.org/abs/1711.06892
- Russo, D., & Van Roy, B. (2014). *Learning to Optimize via Information-Directed Sampling*. NeurIPS. https://arxiv.org/abs/1403.5556; journal version, *Operations Research* 66(1), 230–252 (2018), https://doi.org/10.1287/opre.2017.1663
- Frazier, P. I., Powell, W. B., & Dayanik, S. (2009). *The Knowledge-Gradient Policy for Correlated Normal Beliefs*. *INFORMS Journal on Computing*, 21(4), 599–613. https://doi.org/10.1287/ijoc.1080.0314
- Guez, A., Silver, D., & Dayan, P. (2012). *Efficient Bayes-Adaptive Reinforcement Learning using Sample-Based Search*. NeurIPS. https://arxiv.org/abs/1205.3109; expanded treatment: *Bayes-Adaptive Monte-Carlo Planning*, JAIR (2013), https://www.gatsby.ucl.ac.uk/~dayan/papers/guez_jair2013.pdf
