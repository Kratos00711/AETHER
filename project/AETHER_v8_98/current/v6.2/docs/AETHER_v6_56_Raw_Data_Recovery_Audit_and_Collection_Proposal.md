# AETHER v6.56 — Raw-Data Recovery Audit and Episode-Capture Proposal

**Date:** 3 December 2026  
**Base:** Complete v6.55 integrated workspace  
**Classification:** Artifact recovery audit + development data-capture infrastructure. No experiment execution, new evidence, or gate promotion.

## Executive decision

The v6.49 run-level realized-return table and episode-level reward outcomes are **not recoverable from the currently integrated artifacts without rerunning the 18,874,368 policy-evaluation episodes**. That rerun was not performed. The v6.44 checkpoint archive is intact and permits reconstruction/verification of the frozen candidate and policy inputs, but it does not contain the fresh v6.49 evaluation outcomes. The v6.48 reconstructed 9,216 records concern a different outcome (oracle action mismatch) and are not substitutes for v6.49 realized terminal reward.

v6.56 therefore closes the recovery audit with a negative finding and adds a versioned episode-level evaluator and streaming, checksum-manifested JSONL-gzip writer for a separately approved future collection. These tools were tested only on synthetic fixtures. No new data were generated.

## 1. Recovery audit — inspected artifacts

### 1.1 v6.44 checkpoint source

The v6.44 checkpoint manifest is present at:

`results/dev/uct_v6_44_checkpoints/manifest.json`

SHA-256:

`6af8a7830ed5dc47bd336288cd9b2cc2f776429dd81f7b2b2b9ef080dca5ec50`

The existing `verify_and_load()` path was executed without running UCT or evaluation episodes:

| Artifact | Verified count |
|---|---:|
| Checkpoint units | 1,152 |
| Candidate records | 36,864 |
| Frozen policy maps | 36,864 |
| Candidate/run groups | 9,216 |
| Distinct depth × reward × world environments | 384 |

The checkpoint archive supports recovery of the historical predictor-side inputs (tree/search statistics, visited-state data, policy maps and provenance). It does not store the v6.49 independent evaluation reward vectors.

### 1.2 v6.49 result artifacts

The full result file is:

`results/dev/uct_realized_return_external_outcome_v6_49.json`

SHA-256:

`e658858066f9e2639f2866f04964aab795a37c89e2632350b14cabd17b8ce6a9`

The 128-episode pilot is:

`results/dev/uct_realized_return_external_outcome_v6_49_128ep_pilot.json`

SHA-256:

`2ebc7b9a2483e3296f9d39e6b4e2f58b4bb671987fd40aecdf5b5f6d902b2682`

Both files contain experiment metadata, aggregate validation counts, 12 condition summaries and limitations. Neither contains `result_rows`, row-level OOF predictions, candidate-leaf reward vectors or episode-level reward records. No CSV, Parquet, Feather, Pickle, NPY, NPZ or JSONL export for the v6.49 run-level/episode-level outcomes exists in the integrated `results` tree.

### 1.3 Source-level persistence gap

The v6.49 experiment constructs 9,216 `result_rows` in memory, uses them for grouped CV, then writes only the aggregate `out` object. The prediction records are also removed before serialization.

The v6.49 call to `evaluate_fixed_first_action()` returns the mean reward, standard error, sample variance and terminal-arm indices. It does **not** return the per-episode reward vector. The evaluation cache retains the deterministic exogenous random arrays only during execution; those arrays and the resulting episode rewards are not persisted.

Consequently:

- The 9,216 run-level outcomes cannot be reconstructed from the 12 condition summaries.
- The 36,864 candidate-policy evaluation groups cannot be recovered as episode-level rewards from the aggregate JSON.
- The 18,874,368 terminal-reward observations are absent.
- The 1,536 deterministic evaluation-stream seeds are described by source code/design metadata, but the realized per-episode outcomes are not retained.

### 1.4 Why v6.48 data cannot fill the gap

The earlier v6.48 reconstruction reported 9,216 run-level rows from the same v6.44 checkpoint lineage, but its outcome was exact oracle action-mismatch fraction. v6.49's outcome is mean realized terminal reward from independent evaluation rollouts. Different outcome definitions mean the v6.48 table is not a valid substitute or a source from which v6.49 rewards can be inferred.

### 1.5 Non-blocking source observation

The v6.49 `paired_world_bootstrap()` source contains two consecutive identical `rng.choice(...)` assignments to `chosen`; the first sampled array is overwritten immediately by the second. The retained sample is still a valid with-replacement world-cluster bootstrap draw, so this is a redundant RNG consumption rather than evidence of a biased bootstrap. Removing the redundant draw would change the deterministic resampling sequence and therefore the exact historical interval realization. The historical v6.49 script and reported result were left unchanged. Any cleanup belongs in a separately versioned analysis implementation with its own regression/reproduction record.

### 1.6 Recovery disposition

**Historical v6.49 raw rows: NOT RECOVERED.** The checkpoint-side predictors are recoverable; the v6.49 outcome side is not. A deterministic replay could in principle regenerate the outcomes, but it would rerun 18,874,368 policy-evaluation episodes. That was explicitly not done and must not be labelled recovery of the original persisted raw records.

## 2. v6.56 software additions

### 2.1 Episode-level evaluation primitive

`src/aether_v6/raw_episode_capture_v656.py` adds `evaluate_fixed_first_action_with_episode_records(...)`. It mirrors the v6.49 transition/reward semantics and returns the per-episode terminal reward vector alongside the summary statistics and terminal-arm indices. The historical `uct_policy_evaluation.py` implementation was left unchanged.

### 2.2 Streaming persistence and integrity

`write_episode_records_jsonl_gz(...)` writes an iterable of records to gzip-compressed JSONL, using a temporary SQLite index for bounded-memory checks. It validates:

- schema version and required provenance fields;
- finite rewards and numeric/range constraints;
- SHA-256 digests for checkpoint, environment, policy and exogenous-draw provenance;
- unique policy × episode identity;
- one stable pairing block per source-world × candidate-leaf stream;
- consistent exogenous-draw digest, evaluation seed and RNG implementation across policies sharing a paired episode;
- optional expected episode count per policy and policy count per pairing block.

The writer refuses to overwrite an existing raw artifact or manifest. It emits both a compressed-file SHA-256 and a canonical uncompressed JSONL SHA-256. Validation and file creation are streaming; SQLite is used for uniqueness and pairing checks rather than keeping all record IDs in Python memory.

The record contract includes dataset role (`development` or `confirmatory`), source checkpoint and environment hashes, source-world ID, exploration coefficient, replicate, leaf/policy IDs and policy hash, evaluation stream/pairing IDs, evaluation seed, RNG bit generator/library version, exogenous-draw hash, episode index, terminal arm and terminal reward.

## 3. Proposed collection contract — not approved or executed

If independent review and the gate process later authorize a new development collection, the following capture contract is recommended. It is a logging specification, not a frozen scientific protocol or permission to launch.

### 3.1 Immutable source and derived layers

Persist three linked layers:

1. **Episode layer (source outcome):** one row per policy × source-world × candidate-leaf × evaluation episode, including terminal reward and terminal arm.
2. **Run layer (derived predictor/outcome table):** one row per `(depth, reward_model, source_world_id, exploration, replicate)`, with the four-leaf aggregation and the exact predictor fields. Store the aggregation code/version and source episode-row IDs.
3. **Prediction layer (derived analysis):** one row per held-out run with observed outcome, prediction, outer fold, inner-selected hyperparameters, model/pipeline hash, and training/validation source-world manifests. Persist baseline and extended predictions separately but keyed to the same run IDs.

Never treat a derived run table or a CV summary as a replacement for episode-level source outcomes.

### 3.2 Pairing and grouping rules

- `source_world_id` is the grouping unit for outer/inner validation and world-cluster inference.
- `replicate` identifies repeated search runs within a source world; it is not a grouping key.
- `episode_index` identifies the common-random-number episode within a source-world/candidate-leaf evaluation stream.
- The same exogenous stream must be shared across the policies intended to be paired, and this must be verified by a common stream ID, seed, RNG version and draw hash.
- Bootstrap resample IDs, if used, must be separate from source-world IDs and must never become fold-group labels.

### 3.3 v6.49-like completeness targets (only if that exact design is later approved)

| Unit | Expected count |
|---|---:|
| Depth × reward-model × world strata | 384 |
| Exploration conditions | 3 per depth/reward stratum |
| Search replicates per world/condition | 8 |
| Run-level rows | 9,216 |
| Candidate leaves per run | 4 |
| Policy/leaf evaluation groups | 36,864 |
| Episodes per policy/leaf evaluation | 512 (historical setting; **not** asserted adequate) |
| Episode outcome records | 18,874,368 |
| Common evaluation streams | 1,536 |
| Paired policies per stream | 24 |

These are historical design counts for data-integrity planning only. They do not establish that 512 episodes achieve acceptable precision, especially in the Uniform reward strata. RT-05 remains open pending a disjoint development pilot and a prespecified precision target.

### 3.4 Provenance and environment capture

For each collection, preserve:

- exact source-code commit/archive hash and dependency lockfile;
- checkpoint manifest and every referenced checkpoint hash;
- environment configuration and reward-model parameters;
- policy-map bytes/hash and candidate-leaf definition;
- search seed ledger and evaluation seed ledger, with explicit domain separation;
- PRNG/bit-generator name, library version, stream-generation code hash and exogenous-draw digest;
- hardware/software environment, concurrency and scheduling policy;
- wall time, CPU time, peak memory bytes, rollout counts, coordination/aggregation overhead, deadline and failure status;
- dataset role, collection approval, protocol version and immutable creation timestamp.

Store all eight UCT search-run costs when disagreement is computed. A predictive-feature comparison does not become an equal-resource algorithm comparison unless the full acquisition/coordination cost and a concrete operational comparator are measured under a prespecified resource envelope.

### 3.5 Data-role separation

- Historical v6.44/v6.49 material remains development evidence and must not be relabelled as fresh or confirmatory.
- New development worlds and pilot data may be used for schema, precision, estimator and pipeline design only.
- Confirmatory worlds, seeds, labels and outcomes remain locked until G0–G5 requirements are satisfied and G6 freezes the estimand, model, comparator, resource budget, precision target, multiplicity family, code/configuration and disjoint seed manifest.
- No confirmatory dataset may be used to select context pooling, features, model family, hyperparameters, episode budget or practical-effect threshold.

## 4. Decisions intentionally left open

v6.56 does not decide:

- RT-03: pooled versus separate context models;
- RT-04: operational comparator and equal-resource objective;
- RT-05: episode budget/precision target by stratum;
- RT-06: target population, context weights, primary estimand, practical-effect threshold and multiplicity hierarchy;
- RT-08: whether a future randomized intervention is required for any causal/operational claim.

Those decisions require independent review and an explicit scientific rationale. The writer's technical completeness checks cannot make them on the research team's behalf.

## 5. Validation and execution boundary

- v6.44 checkpoint `verify_and_load()` completed: 1,152 checkpoint units, 36,864 candidate records and 36,864 policy maps verified/loaded.
- v6.56 synthetic capture/evaluator tests plus selected v6.49/v6.55/v6.54 regression tests: 34 passed.
- Broader selected v6.44–v6.56 UCT/protocol regression group: 65 passed.
- Python compilation over `src`, `tests` and `experiments`: passed.
- Full integrated suite: NOT RUN / NOT VERIFIED.
- No UCT searches, evaluation episodes, new worlds, seeds or confirmatory runs were launched.

## 6. Gate state

No gate changes: G0 OPEN; G1 NOT PASSED; G2 OPEN/incomplete; G3 OPEN/not demonstrated; G4 OPEN / NOT PASSED; G5 OPEN/incomplete; G6 NOT FROZEN.

## Conclusion

The v6.49 source checkpoints survive, but its realized-return outcomes do not. v6.56 makes future episode-level persistence technically possible and auditable, without manufacturing historical observations or authorizing a new run. The next legitimate dependency is independent review and approval of the scientific design—not another unreviewed confirmatory execution.
