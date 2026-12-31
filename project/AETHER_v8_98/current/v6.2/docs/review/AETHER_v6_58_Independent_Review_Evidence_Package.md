# AETHER v6.58 — Independent Review Evidence and Reproducibility Package

**Date:** 3 December 2026  
**Base:** Complete v6.57 integrated workspace  
**Classification:** internal evidence-navigation package only. This is not independent review, not preregistration, and not authorization to collect or run confirmatory data.

## Purpose and scope

v6.58 makes the current research cycle reviewable without requiring the reviewer to reconstruct the evidence trail from chat history. It indexes the mathematical specification, master plan, preregistration draft, red-team findings, implementation primitives, tests, historical limitations, and gate closure requirements. Every claim below is bounded by the linked source artifacts. The machine-readable traceability matrix and SHA-256 evidence register are authoritative companions to this memo.

## Important scope distinction

The master plan's central v6 hypothesis remains the integrated meta-decision question: under matched information, simulation, and end-to-end time budgets, does component-aware allocation outperform applicable published methods? The v6.50–v6.57 predictive-value study is a supporting/diagnostic study of whether peer disagreement adds out-of-world predictive information conditional on an acquired peer bundle. It does **not** replace the master-plan hypothesis, satisfy the matched-resource comparison, or establish that AETHER's integrated policy is superior. Any paper must keep these claims and study tracks separate.

## Mathematical regret decomposition — reviewer focus

The v6 mathematical note defines a finite-horizon Bayesian sequential decision problem with episode-persistent latent parameter, a Bayes-adaptive policy class, and a perfect-information oracle that receives only the latent parameter while retaining the same physical actions, horizon, rewards, and observation opportunities. It defines EVPI, reference-relative computational regret, and total regret, then proves the identity by adding and subtracting the Bayes-adaptive value. The identity is algebraic; the substantive questions are policy-class compatibility, oracle information structure, admissibility of the computed policy, independence of planner randomization from the true latent parameter conditional on history, and reference error bounds.

The note explicitly does not prove that estimating the components is easy, that the components predict the best computation, or that AETHER's meta-policy beats BMPS, VOC, IDS/V-IDS, KG, or BAMCP. Human review of the assumptions and oracle structure remains required (G0).

## Current evidence boundaries

- v6.44–v6.49 are development/hypothesis-generating analyses. v6.49 reuses v6.44 worlds and frozen policies; it is not an independent replication.
- v6.49 aggregate artifacts do not retain the 9,216 run-level rows, OOF predictions, or episode-level reward vectors. The 18,874,368 episode outcomes are not available for retrospective paired uncertainty reconstruction. v6.48's oracle-action mismatch outcome is not interchangeable with v6.49 realized terminal reward.
- v6.52–v6.56 add tested primitives for grouped folds, paired resampling, nested grouped-CV, v6.49 schema adaptation, and future raw episode capture. Synthetic tests establish software behavior on fixtures, not empirical validity on absent historical raw data.
- The v6.57 context-model, precision, estimand, and multiplicity choices are review candidates only. None has been accepted by an independent reviewer.
- G1 remains NOT PASSED; G2/G3/G5 remain open; G4 remains OPEN / NOT PASSED; G6 is NOT FROZEN.

## RT-01–RT-08 traceability summary

| Finding | Current engineering/design disposition | Remaining blocker |
|---|---|---|
| RT-01 | Source-world grouped fold/bootstrap primitives and nested grouped-CV implemented; partially mitigated | End-to-end full-pipeline uncertainty integration and review |
| RT-02 | Future episode capture and pairing provenance implemented; historical v6.49 raw rewards unavailable | New authorized disjoint development collection; historical gap remains |
| RT-03 | Separate context models primary / pooled interactions sensitivity proposed | Independent reviewer decision |
| RT-04 | Predictive claim narrowed; no equal-resource superiority claim | Comparator required only if operational claim retained |
| RT-05 | Fixed-N pilot formula proposed; 5% target provisional | Reviewer-approved target and authorized disjoint pilot |
| RT-06 | One macro primary estimand and secondary family proposed | Target weights, practical threshold, inference and multiplicity approval |
| RT-07 | Grouped nested-CV and schema adapter implemented/tested synthetically | Actual data integration, caller-side preprocessing audit, full-pipeline bootstrap |
| RT-08 | Causal/operational claims excluded from predictive study | Separate randomized matched-resource intervention if such claims are pursued |

See `AETHER_v6_58_Traceability_Matrix.json` for detailed evidence paths and gate dependencies.

## Reproduction instructions

Run from `current/v6.2` after installing the pinned/declared requirements in `requirements.txt`:

```bash
python -m pip install -r requirements.txt
PYTHONPATH=src python -m pytest -q
PYTHONPATH=src python -m compileall -q src tests experiments
```

The full integrated suite was **not run in v6.58** and remains NOT VERIFIED. Previous version-specific targeted test counts must not be represented as a current full-suite pass. For targeted review of the recent statistical pipeline:

```bash
PYTHONPATH=src python -m pytest -q tests/test_study_protocol_v652.py tests/test_nested_grouped_cv_v654.py tests/test_v649_analysis_schema_v655.py tests/test_raw_episode_capture_v656.py tests/test_v651_review_readiness.py
```

Verify evidence files against `AETHER_v6_58_Reviewer_Evidence_Register.json`; verify the full workspace using `WORKSPACE_SHA256SUMS_v6_58.json` and package using `PACKAGE_SHA256SUMS_v6_58.json`. The manifests intentionally exclude themselves.

## Required reviewer workflow

1. Confirm independence, expertise, prior involvement, and conflicts of interest.
2. Verify the exact v6.58 workspace ZIP hash and the individual source hashes in the evidence register.
3. Read the master plan and regret decomposition first; then the v6.50 study audit, v6.51 red-team findings, v6.52–v6.56 implementation/audit records, and v6.57 statistical design memo.
4. Decide each RT item and each gate-relevant issue as ACCEPT / REVISE / REJECT / UNABLE TO ASSESS, with rationale and required evidence.
5. Record all blocking comments, resolution criteria, signed date, and reviewed hashes.
6. Do not authorize confirmatory seeds or runs until applicable gates pass and G6 is frozen.

The existing v6.51/v6.57 reviewer forms remain available; this package does not fill them on the reviewer's behalf.

## Non-negotiable execution boundary

No new worlds, UCT searches, evaluation episodes, seeds, confirmatory runs, or exploration-coefficient changes were performed or authorized in v6.58. No raw historical outcomes were reconstructed. No scientific gate is promoted.
