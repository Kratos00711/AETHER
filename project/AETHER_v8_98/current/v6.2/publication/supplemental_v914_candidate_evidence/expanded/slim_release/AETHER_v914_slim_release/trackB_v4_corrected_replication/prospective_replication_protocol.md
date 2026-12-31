# AETHER Track B v4 — prospective corrected independent replication protocol

**Created:** 2026-12-06, after audit of the frozen v4 execution artifacts and before generating the new replication seed family.
**Classification:** prospective internal replication of a corrected analysis implementation; it is NOT represented as the original preregistered confirmatory analysis and does not overwrite or rehabilitate the original outputs.

## Reason for amendment

Code inspection found that the original G1 evaluator computed the candidate's reward from latent `high/low` quality rather than the observed screen and posterior. The original H2 evaluator likewise computed full diagnostic accuracy from latent quality. This grants the evaluated policy access to information unavailable to the controller. These two original outcome analyses are therefore retained but flagged invalid for policy-value inference. This amendment prospectively specifies observable-information evaluators for a new, disjoint seed family.

## Frozen design retained

- One-project prior P(high)=0.5; screen sensitivity/specificity 0.95; diagnostic accuracies q_high=0.99 and q_low=0.51; two fair latent bits; terminal XOR accuracy.
- G1: full-horizon screen-plus-two-diagnostic policy versus B1 and depth-2; 64 independent roots; minimum point improvement 0.02 and paired 95% bootstrap lower endpoint >0; 10,000 paired root bootstrap resamples.
- G2: 100 independent Monte Carlo replications, M=2048; exact targets V_BA=.7402, EVPI=.2598, R_comp=.2402, R_total=.5; bootstrap upper 95% RMSE <=.025; closure <=1e-12.
- G3: 64 multi-project roots; privileged oracle versus equal split; mean gain >=.01 and paired bootstrap lower endpoint >0.
- H2: 64 roots; posterior-adaptive stopping versus fixed-three-query policy; non-inferiority margin -0.02 and fewer expected queries.
- H3/H4: 64 roots; dynamic allocator versus equal split; point gain >=.01 and paired bootstrap lower endpoint >0. H4 additionally requires both methods' p95 end-to-end latency <=10ms.
- H2/H3/H4 are treated as a three-comparison family with Holm adjustment of one-sided paired t-test p-values; effect sizes and intervals remain primary interpretation, not p-values alone.

## Corrected observable-information estimators

- G1: draw latent quality and a screen observation. The planner's expected terminal accuracy is calculated using `P(high | screen)`; it never receives latent quality. B1 and depth-2 remain chance-level because fewer than both diagnostic bits are observed.
- H2: both adaptive and fixed policies are valued conditional on the public screen via the posterior. The adaptive rule uses the posterior expected incremental value and the registered cost. The fixed comparator is selected ex ante from fixed budgets 0,1,2,3; fixed-three is retained only if it has the highest ex-ante expected net utility.
- G3/H3/H4: the controller sees only screen observations and stakes. Latent quality is used only by the evaluator to calculate expected terminal reward, never by the allocation rule.

## Replication and provenance

- Fresh OS-entropy-derived seeds are generated after this protocol file is written and saved in `V9_13_REPLICATION_SEED_MANIFEST.json`.
- The replication implementation is standalone and does not import the frozen v4 experiment evaluators or analysis script. It independently implements the model equations, posterior, allocation rules, metrics, and tests.
- Original v4 files remain immutable. Results are classified as a corrected prospective replication, not a retroactive preregistered confirmation.
- Any deviation, failed run, or unresolved discrepancy is recorded. No claim of external validity or superiority over excluded literature algorithms is permitted.
