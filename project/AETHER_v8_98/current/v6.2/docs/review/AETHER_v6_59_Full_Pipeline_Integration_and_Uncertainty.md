# AETHER v6.59 — Development Pipeline Integration and Full-Procedure Uncertainty

**Date:** 3 December 2026  
**Base:** Complete v6.58 integrated workspace  
**Classification:** development infrastructure and synthetic-fixture validation only. This is not a confirmatory analysis, preregistration, independent review, or gate authorization.

## 1. Scope

v6.59 connects the existing episode-capture, run-schema, nested grouped-CV, and uncertainty components in one development workflow. It adds a paired source-world cluster bootstrap that repeats the complete nested model-selection and evaluation procedure for each bootstrap draw.

The new module is `src/aether_v6/full_pipeline_bootstrap_v659.py`.

## 2. Workflow

1. **Capture:** `raw_episode_capture_v656.write_episode_records_jsonl_gz` validates and persists episode-level development outcomes with pairing provenance and a SHA-256 manifest.
2. **Run-level analysis table:** the exact v6.49-compatible row schema is supplied to `adapt_v649_run_records`; the adapter does not infer missing v6.49 historical rows from aggregate JSON.
3. **Schema validation:** `validate_v649_run_records` checks row identity, source-world membership, replicate balance, feature ranges and finite outcomes.
4. **Nested grouped CV:** `run_nested_grouped_cv` performs inner-only candidate selection, outer refit and OOF prediction. Learned preprocessing must remain inside the estimator/Pipeline.
5. **Full-procedure uncertainty:** `paired_cluster_bootstrap_nested_cv` samples source worlds with replacement and reruns nested CV for both estimators on the same resample and fold seed.
6. **Report:** `write_development_report_json` writes a hashable JSON report with a fixed development-only classification and refuses to overwrite an existing report.

## 3. Bootstrap design and interpretation

The bootstrap unit is the original `source_world_id`, not an individual row or replicate. Repeated draws of the same world retain the same source-world grouping key so duplicate copies cannot appear in separate CV folds. `bootstrap_draw_id` distinguishes repeated row copies for provenance only; it is never used as the fold grouping key.

For each valid bootstrap draw, both estimators receive the same sampled worlds and deterministic fold seed. Candidate selection is repeated inside inner folds and the selected estimator is refitted on each outer training partition. The returned contrast is:

`delta_rmse = RMSE(estimator_a) - RMSE(estimator_b)`

Negative values favor estimator A. The 95% percentile interval is descriptive development uncertainty only. It is not confirmatory inference, and it does not resolve the v6.57 target-weighting, multiplicity, practical-threshold, or context-model decisions.

The function currently accepts exactly one fixed `(depth, reward_model, exploration)` condition per call. It does not silently pool cells or define the macro estimand. The caller must supply model pipelines and parameter grids. Preprocessing outside those pipelines remains a leakage risk that cannot be detected automatically.

The minimum of 20 bootstrap draws is a software/testing floor, not an inferential recommendation. Any future inferential use requires an independently reviewed resampling plan, justified number of draws, target estimand, multiplicity handling and a frozen protocol.

## 4. Validation

New tests cover:
- End-to-end synthetic episode capture, JSONL persistence, schema adaptation and validation.
- Nested grouped-CV for two candidate estimators, including repeated inner model selection and outer refitting.
- Paired source-world bootstrap, deterministic output and report metadata.
- Rejection of multiple condition cells and undersized bootstrap requests.
- Atomic, hashable, no-overwrite development report writing.

Combined targeted regression command:

```bash
PYTHONPATH=src:. pytest -q \
  tests/test_full_pipeline_bootstrap_v659.py \
  tests/test_raw_episode_capture_v656.py \
  tests/test_v649_analysis_schema_v655.py \
  tests/test_nested_grouped_cv_v654.py \
  tests/test_study_protocol_v652.py \
  tests/test_v651_review_readiness.py
```

**Result:** 42 passed in 3.03 seconds. `compileall` over `src`, `tests`, and `experiments` passed.

The full 329-test integrated suite was attempted but did not complete within the available execution window. The initial `PYTHONPATH=src` invocation also exposed two test modules that require the repository root on `PYTHONPATH`; rerunning with `PYTHONPATH=src:.` collected successfully but the monolithic run timed out. The high-precision and quadrature test files that appeared at the timeout boundary passed when run individually. Therefore the full integrated suite remains **NOT VERIFIED**; no assertion failure is inferred from the timeout.

## 5. Boundaries and unresolved items

- All tests use synthetic development fixtures. No v6.49 historical run-level rows, OOF predictions or episode reward vectors were recovered.
- The v6.56 episode writer is a persistence primitive; it does not authorize or initiate data collection.
- This integration does not choose pooled versus separate context models, establish equal-resource operational superiority, or resolve the primary estimand/multiplicity family.
- Canonical BMPS, Dynamic VOC, IDS/V-IDS, KG and BAMCP baseline coverage/fidelity still requires a dedicated source-to-master-plan audit and independent review.
- RT-01/RT-07 are further mitigated by the end-to-end synthetic workflow but remain partially open pending actual authorized data integration, full-suite verification, caller-side preprocessing audit and independent review.
- RT-02 historical v6.49 raw-data loss remains permanent for the current workspace unless original source artifacts are located; new collection cannot retroactively recover those observations.
- RT-03, RT-04, RT-05, RT-06 and RT-08 remain open.

## 6. Execution boundary and gates

No worlds, UCT searches, AETHER evaluation episodes, confirmatory seeds or confirmatory runs were generated. The synthetic fixture test creates only small software-test records. No exploration coefficient was selected or changed. No gate was promoted.

G0 OPEN; G1 NOT PASSED; G2 OPEN / INCOMPLETE; G3 OPEN / NOT DEMONSTRATED; G4 OPEN / NOT PASSED; G5 OPEN / INCOMPLETE; G6 NOT FROZEN.
