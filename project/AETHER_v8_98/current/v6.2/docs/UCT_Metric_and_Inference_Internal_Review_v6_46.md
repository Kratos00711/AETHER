# AETHER v6.46 — Internal metric and inference review

**Classification:** internal reproducibility and estimand-sensitivity audit of v6.44/v6.45 development data. This is not an external independent review, a new replication, or a confirmatory study.

## Scope

The review focused on (1) exact reconstruction of the v6.44 run-level disagreement metric from hashed checkpoint policy maps, (2) sensitivity to pair-specific common-visited-state supports, and (3) terminology/interpretation of the v6.45 multiplicity procedure.

## 1. Exact reconstruction

- Verified all 1,152 v6.44 checkpoint files against their SHA-256 manifest.
- Reconstructed 36,864 candidate records and 36,864 policy maps.
- Rebuilt 9,216 run-level records.
- Independently recomputed the leave-one-run-out disagreement metric from each run's policy and its seven peer policies, using each pair's common visited states.
- Maximum absolute difference from the stored v6.44 aggregate metric: **0.0**.

This verifies computational reproducibility of the metric definition and implementation on the archived records. It does not validate the metric as a causal or uniquely appropriate construct.

## 2. Alternative fixed-support estimand

The original metric compares each run with each of its seven peers on that pair's common visited states. Pairwise supports can differ across peers.

A stricter sensitivity metric was therefore constructed: for each candidate leaf, restrict all eight run comparisons to the intersection of states visited by all eight runs; calculate each run's average mismatch against its seven peers on this fixed support; then average across the four candidate leaves.

Results:

- The strict-support disagreement coefficient was positive in all 12 depth × reward × exploration cells.
- All 12 exploratory 95% world-cluster percentile-bootstrap intervals excluded zero (1,000 draws per cell).
- Maximum absolute coefficient change relative to the original disagreement metric: **0.0002763**.
- Within-world Pearson correlations between regret and strict-support disagreement ranged from **0.402 to 0.758**.
- Mean pairwise Jaccard overlap was at least 0.991 in every depth-4 condition and 1.0 in most depth-3 conditions.

This suggests that the v6.44 association is not materially driven by the use of different pair-specific visited-state supports in this benchmark. However, the strict intersection conditions on states visited by all eight runs and can exclude hard-to-reach states. It is a sensitivity estimand, not an automatic replacement for the original estimand.

## 3. Interpretation of the disagreement metric

The metric is a **peer-relative policy outlier score**: how much one run's extracted policy differs from the other seven runs, averaged across candidate leaves and common visited states.

It is not:
- temporal instability within a single UCT run;
- a direct estimate of posterior uncertainty;
- a causal treatment or intervention;
- equivalent to policy regret.

Regret and disagreement are both computed from the same extracted policy maps. Their association may partly reflect shared policy geometry and the fact that peer consensus is more stable in some worlds than others. A future confirmatory design should include an independently defined policy-quality or decision-stability outcome, and should test interventions that alter disagreement without using the same policy map to define both predictor and outcome.

## 4. v6.45 maxT terminology clarification

The v6.45 code resamples paired worlds within each depth × reward-model stratum, computes bootstrap coefficient deviations from the observed coefficients, and standardizes each coefficient's deviations by its **full bootstrap standard deviation**, then takes the maximum absolute standardized deviation across the 12 coefficients.

This is accurately described as a **bootstrap max-standardized-deviation (fixed-bootstrap-SE maxT-style) procedure**. It is not a fully re-studentized bootstrap-t procedure, because a separate standard error is not recomputed inside every bootstrap draw. The v6.45 numeric intervals are preserved as historical results; this note clarifies the method label and scope rather than silently rewriting them.

The 2,000-draw Monte Carlo p-value floor remains ≤1/2001. The max-standardized-deviation calibration is an approximate cluster-bootstrap family-wise procedure under the chosen resampling design; it does not protect against model misspecification, omitted variables, selection, or causal ambiguity. A confirmatory analysis should pre-specify and, if desired, compare this method with a re-studentized maxT or a wild-cluster bootstrap.

## 5. Remaining review issues

1. External human statistical review remains outstanding.
2. The primary model is observational and includes only measured effort covariates.
3. Wall-clock timing is noisy and hardware-dependent.
4. The effective number of independent units is the number of worlds, not the number of run rows or candidate leaves.
5. v6.44/v6.45 remain development evidence; no confirmatory seed manifest exists.
6. No causal, algorithm-superiority, or Gaussian posterior-calibration claim is supported.

## Reproduction

```bash
cd current/v6.2
python experiments/uct_metric_inference_review_v646.py
PYTHONPATH=src pytest -q tests/test_uct_metric_inference_review_v646.py
```

Machine-readable output: `results/dev/uct_metric_inference_review_v6_46.json`.
