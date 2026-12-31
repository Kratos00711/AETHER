# AETHER v6.51 — Internal Red-Team Findings

| ID | Severity | Finding | Required safeguard | Status |
|---|---|---|---|---|
| RT-01 | Critical | Bootstrap copies of the same source world could leak across folds if assigned independently. | Keep all bootstrap copies of one source-world ID in one fold. | Added to candidate protocol; implementation pending |
| RT-02 | Critical | v6.49 JSON lacks episode-level paired outcomes/covariance needed to propagate common-random-number evaluation noise. | Persist episode-level rewards or validated paired sufficient statistics; resample paired episode IDs jointly. | Added to candidate protocol; implementation pending |
| RT-03 | High | v6.50 does not fully specify separate versus pooled context models. | Review candidate specifies separate models per context × condition; independent reviewer must decide before registration. | Awaiting review |
| RT-04 | High | Eight-search disagreement acquisition cost is not compared against a concrete equal-resource comparator. | Record aggregate CPU, elapsed latency, coordination, memory, concurrency and deadline misses; define comparator and objective. | Awaiting review |
| RT-05 | High | v6.49 run-level MC precision ratio cannot be transferred to leaf-level estimands. | Independent fresh-development pilot; fixed conservative episode budget by stratum. | Awaiting review |
| RT-06 | High | Primary macro estimand and 48 secondary context-cell estimates require an explicit inferential hierarchy. | One primary test; predeclared multiplicity family for secondary contrasts. | Awaiting review |
| RT-07 | High | Fold refitting, duplicate cluster handling, model selection and deterministic fold assignment need exact implementation rules. | Freeze preprocessing/model/folds; nested selection only; grouped source-world folds. | Candidate rules drafted; implementation pending |
| RT-08 | Critical | Predictive association cannot establish intervention benefit. | Separate randomized matched-budget intervention for any causal/operational improvement claim. | Claim boundary explicitly retained |

## Audit scope

This is an internal review of the supplied source and design documents. It is not an independent human review and does not close G0.
