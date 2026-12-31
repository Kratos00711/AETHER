# AETHER G0–G6: Exit Criteria, Dependencies, and When Confirmatory Work Begins

**Version:** v7.63  
**Status:** execution-control clarification; no thresholds changed and no gate promoted.  
**Active line:** `current/v6.2`  
**Classification:** development planning only.

## 1. The short answer

G0–G5 are readiness/evidence gates. They must all pass before the confirmatory protocol is frozen. G6 is the preregistration and hash-freeze gate: it is passed **after G0–G5 pass and before confirmatory outcomes are collected**. Passing G6 does not itself mean the research has succeeded. It means the confirmatory study is locked and may begin.

After G6, the team executes the frozen confirmatory study, reports positive, negative, and inconclusive outcomes, completes independent reproduction, and then performs the final evidence/release freeze. A failed confirmatory hypothesis is not repaired by changing thresholds or rerunning with a new seed set.

## 2. Gate-by-gate exit criteria

| Gate | What must be true to pass | What is still missing now | Can internal engineering alone close it? |
|---|---|---|---|
| **G0 — theorem and estimand review** | A qualified independent human expert reviews the regret decomposition, policy-class compatibility, EVPI oracle information structure, admissibility of the computational policy, posterior-sampling independence, reference error, and sequential estimands; written comments and conflict/qualification declaration are recorded; all blocking comments are resolved. | No independent human review has occurred. | **No.** The research team must obtain an independent reviewer. Internal red-team checks are useful preparation but cannot close G0. |
| **G1 — genuine computation necessity** | On a predeclared development benchmark, the full planner demonstrates the registered practical improvement over both genuinely executed posterior-mean greedy B1 and depth-d expectimax under paired roots, matched information and resource budgets; exact Bayes-adaptive DP agrees on tractable calibration instances. The lower endpoint of the paired root-cluster 95% CI must exceed a positive, predeclared `delta_nec`. | Current BAMCP pilot did not beat depth-2 expectimax; the final depth, leaf evaluator, margin, budget and seed count need to be fixed on development data before the gate run. | **Yes**, for development-stage evidence, once the design and thresholds are frozen internally and then reviewed as part of G0/G4. No confirmatory roots. |
| **G2 — estimator calibration** | EVPI, R_comp, R_total and allocator-facing estimates have validated bias/error and interval coverage across exact-DP calibration instances, unique-best and tied-best states, sequential posterior states, adaptive policy selection, nested Monte Carlo, and reference error. Coverage/error tolerances and support assumptions are predeclared. | Existing finite-world and bounded-iid checks are partial; sequential posterior-state, adaptive-policy and nested-MC calibration remain incomplete. | **Yes**, for technical calibration on development/reference instances. Independent review remains required for G0. |
| **G3 — deployable allocation headroom** | The deployable AETHER allocator improves the predeclared objective over equal split and the strongest deployable allocation baseline under the same information, computation and wall-clock budgets; oracle headroom is positive and reported only as a non-deployable upper-bound diagnostic; fairness/minimum-share constraints and sensitivity are validated. | Deployable multi-project allocator evidence, headroom/fairness, and matched runtime comparison are not established. | **Yes**, using development roots and a frozen evaluation design. Do not use oracle performance as deployable evidence. |
| **G4 — canonical comparator fidelity and tuning parity** | Every comparator in each role-specific panel is either (a) source-faithful and validated on canonical reference cases/paper-reported task settings, or (b) explicitly excluded/N/A with a justified scope note. Tuning/evaluation counts, information access, computation and wall-clock budgets are matched or transparently bounded. A qualified independent reviewer signs off the source-to-implementation mapping and deviations. | Several implementations are restricted specializations; BMPS paper-scale grid incomplete; IDS/V-IDS policy-level reproduction incomplete; Gaussian KG now has a bounded source-aligned policy diagnostic; VOC paper benchmark and Bayes UCT/VOI-based methods incomplete; BAMCP paper domains incomplete; external sign-off absent. | **Partly.** All code, reference cases and internal parity checks can be developed internally. The required independent sign-off cannot. |
| **G5 — power and end-to-end runtime** | The full integrated workload has a predeclared precision/power target and feasible sample size; the complete pipeline (posterior inference, planner, meta-controller, allocator, environment, scoring, IPC, logging) meets the declared process-level deadline/resource envelope on pinned hardware; report tail latency, timeout/fallback, throughput and memory. | Full integrated workload power/precision and deadline feasibility remain incomplete; cold-start/deadline risk has been observed. | **Yes**, for the declared hardware and development workload, after the comparator panel and pipeline are stable. It is not hard real-time certification. |
| **G6 — preregistration and freeze** | Only after G0–G5 pass: freeze the primary estimand/hypotheses, margins, methods, conditions, seed and world manifests, code/config/dependency hashes, resource contract, exclusion/missing-data rules, statistical analysis, power rationale, and reproduction runbook. Independent reviewer approves the final preregistration. | Current preregistration is draft; no confirmatory seed/world manifest exists; thresholds, final comparator panel and analysis package are not frozen. | **No, not yet.** It is a controlled freeze operation after all preceding gates pass. |

## 3. Dependency order and what happens after G6

1. **Now — canonical comparator reproduction (G4 workstream):** build source-anchored implementations and paper-task reproductions, retain restricted variants as such, and run only bounded development/reference checks.
2. **In parallel — G1/G2/G3/G5 technical work:** continue development-only necessity, estimator, allocator and runtime validation. These workstreams can progress without an external reviewer.
3. **Independent human review:** obtain written G0 review and G4 comparator sign-off. If no reviewer is available, keep both gates open; do not relabel internal work as independent.
4. **G0–G5 readiness decision:** all six evidence conditions (G0 through G5) must pass. A gate may fail or remain inconclusive; if so, report it and continue development-only repair or narrow the research claim.
5. **G6 freeze:** preregister and hash-freeze the complete confirmatory package and disjoint confirmatory seed/world manifests. This is the authorization boundary.
6. **Confirmatory execution:** run the frozen study once according to the preregistration. Do not tune, change thresholds, or replace failed conditions after inspecting outcomes.
7. **Independent reproduction and final evidence freeze:** an independent party reproduces the analysis/results from the frozen artifacts; reconcile discrepancies; freeze the final release/evidence archive.
8. **Paper preparation:** only after the scientific evidence is settled. A paper can report negative or mixed results; gate passing is not a guarantee of a positive hypothesis.

## 4. When will the gates pass?

There is no honest calendar date yet. G1, G2, G3 and G5 can be advanced by the current team with bounded development experiments. G4 can be made technically ready internally, but its independent sign-off still needs a reviewer. G0 cannot pass without a qualified independent human review. G6 is deliberately last among the readiness gates and must not be frozen early.

The first external-review dependency is therefore not a reason to stop coding. We can complete the canonical comparator reproduction and prepare a compact review packet now. When a suitable faculty member/researcher becomes available, they can inspect the already documented source mappings, mathematical assumptions and deviations rather than starting from scratch.

## 5. Non-negotiable safeguards

- No confirmatory seed generation or confirmatory run before G0–G5 pass and G6 freeze.
- No gate promotion based solely on unit tests, toy references, internal review, or a passing engineering release.
- No threshold or estimand changes after confirmatory outcomes are inspected.
- No universal leaderboard across unlike comparator roles; report role-specific panels and N/A decisions.
- No SOTA or general superiority claim without the corresponding evidence.
- Preserve Track A negative results, Track B v4 frozen evidence, and all historical P0–P11 material.

## 6. Source documents governing this schedule

- `Master_Plan_v6.md`
- `docs/Research_Program_Integration_Plan_v6.md`
- `docs/G1_H4_Repair_Protocol.md`
- `docs/Regret_Decomposition_v6.md`
- `docs/AETHER_v6_51_Review_Readiness_and_Red_Team_Audit.md`
- `docs/AETHER_v6_60_Canonical_Baseline_Fidelity_Audit.md`
- `docs/AETHER_v6_50` independent predictive-value design audit

This document clarifies dependencies and exit evidence. It does not change any existing scientific gate criterion or promote a gate.
