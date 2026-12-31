# AETHER v8.85 — Consolidated BBRL source and protocol audit

**Date:** 2026-12-05  
**Active development line:** `current/v6.2`  
**Parent:** v8.84  
**Status:** source acquisition still blocked; source-backed/native claims remain unverified.

## 1. Purpose of this consolidated checkpoint

The user requested more substantive content in each version rather than a sequence of tiny increments. v8.85 therefore consolidates four related workstreams into one checkpoint:

1. release identity and immutable-source admission requirements;
2. exact separation of the historical BBRL evaluation protocol from AETHER's prospective matched-budget protocol;
3. a source-backed SBOSS parser verification contract targeting the documented `--delta`/`--C` bug;
4. a single evidence ledger for source, supplements, CMake/license inspection, native build, and test status.

This is a research-engineering and admission checkpoint. It is not a source reproduction, native port, confirmatory experiment, or gate promotion.

## 2. Release identity and provenance

The BBRL repository landing/release material previously inspected identifies candidate tag `2.0` and abbreviated commit `5bc9913`. The abbreviated value is not treated as a full commit SHA, tag-object SHA, or proof of the exact source revision used to generate the paper's experiments.

A source archive must be pinned to a resolved full commit object ID. GitHub documents that archives generated from a commit ID preserve extracted file contents for that commit, while tag/branch names can move; archive compression bytes may differ even when extracted contents are identical. Accordingly, record both:

- the exact full commit SHA and the URL used to retrieve it;
- the downloaded archive SHA-256 and a canonical extracted-tree manifest SHA-256.

Do not use an archive hash as a substitute for a source-tree hash. The former identifies the downloaded container bytes; the latter identifies the extracted file paths and contents under the manifest's canonicalization rule.

### Current state

| Evidence item | v8.85 status |
|---|---|
| Candidate tag | `2.0` observed |
| Abbreviated commit | `5bc9913` observed |
| Full commit SHA | Not resolved |
| Tag object / signature | Not verified |
| Commit-pinned archive bytes | Not retrieved |
| Archive SHA-256 | Not available |
| Extracted source-tree manifest | Not available |
| CMake graph | Not inspected |
| Exact license bytes | Not inspected |

## 3. Acquisition attempt record

A new runtime retrieval attempt was made for four exact resources:

- GitHub API tag resolution endpoint for `mcastron/BBRL` tag `2.0`;
- GitHub tag source archive for `2.0`;
- PLOS S2 supplementary PDF, DOI `10.1371/journal.pone.0157088.s002`;
- PLOS S3 supplementary PDF, DOI `10.1371/journal.pone.0157088.s003`.

All four runtime requests failed before HTTP response because DNS name resolution was temporarily unavailable. The web index still exposes the article's supplement labels and titles, but that metadata is not PDF content and cannot be used to claim that either supplement was downloaded or inspected.

This is a bounded acquisition failure record, not proof that the upstream resources are unavailable. Do not repeatedly retry the same runtime endpoints without a meaningful change in network conditions or retrieval channel.

## 4. Historical BBRL versus prospective AETHER protocol

These protocols answer different questions and must not be collapsed into one benchmark claim.

| Dimension | Historical BBRL paper protocol | AETHER prospective protocol |
|---|---|---|
| Primary evaluation unit | Sampled MDP from test distribution | Preregistered matched case/seed unit |
| Trajectories | One trajectory per sampled MDP | Must be defined by the AETHER experiment contract; do not infer from BBRL |
| Computation control | No explicit computation budget passed to agents | Explicit matched computation budgets |
| Information control | Prior/test-distribution setup from BBRL benchmark | Matched information budget across methods |
| Timing | Offline and online timing distinguished | Wall-clock constraints and phase accounting explicitly recorded |
| Purpose | Retrospective reproduction/comparison under paper protocol | Prospective comparison under matched resource constraints |
| Equivalence claim | Not applicable | No BBRL equivalence claimed |

The one-trajectory-per-sampled-MDP boundary is preserved. It must not be silently changed to repeated trajectories, pooled episodes, or an AETHER-style fixed computation budget when describing the historical benchmark. Conversely, a BBRL reproduction does not establish AETHER's prospective matched-budget fairness.

## 5. SBOSS parser bug: evidence and exact verification target

The upstream v1.4 changelog previously inspected records a parser bug: the `--delta` option was parsed using the `--C` flag. This is useful historical evidence of a specific bug class. It does **not** establish whether the v2.0 source contains the correction.

The next source-backed audit must inspect the exact v2.0 parser implementation and verify:

1. where `--delta` is registered;
2. where `--C` is registered;
3. each option's destination variable, type, and default;
4. whether parsing one option mutates the other option's value;
5. whether help text and runtime configuration report the same values;
6. whether the compiled upstream executable preserves the values under distinct sentinel inputs.

### Sentinel matrix (specified, not executed)

| Case | `--delta` input | `--C` input | Expected check |
|---|---:|---:|---|
| delta only | 0.17 | 3.0 | `delta` changes; `C` stays at its independent default |
| C only | 0.23 | 7.0 | `C` changes; `delta` stays at its independent default |
| both distinct | 0.11 | 9.0 | both values survive independently |

The actual upstream defaults must first be read from source. The table's values are deliberately distinct sentinels, not recommended algorithm hyperparameters. A passing Python unit test of this contract is not a passing native parser test.

## 6. Native build admission sequence

No native build should begin until the source snapshot is admitted. Required order:

1. resolve tag `2.0` to a full commit SHA and record tag-object details if annotated;
2. retrieve source archive pinned to that commit;
3. hash archive bytes before extraction;
4. safely extract and create canonical per-file SHA-256 manifest;
5. verify the extracted-tree digest against the source archive extraction;
6. inspect `SBOSSAgent` parser implementation and exact option defaults;
7. inspect `CMakeLists.txt`, dependency declarations, compiler requirements, and license bytes;
8. create a clean isolated build directory and record toolchain versions;
9. compile without modifying upstream source, or record every patch as a separate diff;
10. run the sentinel matrix and retain raw command lines, stdout/stderr, exit codes, binary hash, source-tree hash, and environment metadata.

A native build passing is not algorithm parity. Parser correctness is not full SBOSS behavioral parity. Full parity requires a separately specified set of input/output differential tests and reference conditions.

## 7. Supplementary material review plan

S2 is titled **MDP distributions in detail**. S3 is titled **Paired sampled Z-test**. The article index identifies these materials but does not provide the full content in the current retrieval state.

When bytes become available:

- verify PDF signature and size;
- compute SHA-256 for each original PDF;
- extract text while retaining page boundaries;
- inspect S2 against Appendix B / MDP distribution tables and preserve discrepancies rather than silently reconciling them;
- inspect S3 against the paper's paired test description, statistic, assumptions, and interpretation;
- record all equations and definitions with page-level provenance;
- keep paper-literal formulas separate from conventional statistical alternatives already represented in the workspace.

## 8. Evidence and claim boundaries

The v8.85 module enforces the following invariants:

- an abbreviated SHA cannot be accepted as a full commit SHA;
- source archive and supplement retrieval flags remain false until actual bytes are available;
- parser-source inspection, option-registration verification, CMake/license inspection, native build, and native sentinel execution remain false;
- historical BBRL protocol fields remain fixed;
- AETHER's prospective matched-budget protocol cannot be declared equivalent to historical BBRL;
- no research gate can be changed by this checkpoint;
- no confirmatory experiment is authorized by this checkpoint.

The source-admission helper validates metadata shape only. It does not authenticate bytes or independently prove that caller-supplied hashes came from the stated upstream source. That proof requires retained artifacts and reproducible local hashing.

## 9. Validation performed

- New v8.85 focused contract tests: **22 passed**.
- The tests cover fail-closed retrieval claims, source/native overclaim rejection, protocol separation, the three sentinel cases, full-SHA shape, required source inventory, and metadata-only admission behavior.
- Full repository suite: not run at the time this document was created.
- Native BBRL build: not run.
- Native parser test: not run.
- S2/S3 content review: not run.
- Confirmatory N=500 experiments: not authorized and not run.

## 10. Gate and authorization state

No gate state changes in v8.85. G0 remains open; G1 is not passed; G2/G3/G4/G5 remain open or incomplete; G6 is not frozen. No preregistration, confirmatory experiment, tuning campaign, or paper drafting is initiated by this batch.

## 11. Next consolidated work package

The next meaningful source-backed package should combine:

- acquisition of exact BBRL 2.0 commit-pinned source bytes;
- S2 and S3 PDF acquisition and content extraction;
- immutable artifact and tree manifests;
- source review of SBOSS parser, CMake, and license;
- isolated native build and sentinel test only after successful source admission;
- source-to-paper revision compatibility assessment.

If the network remains unavailable, the correct output is a clearly marked blocked acquisition record—not synthetic source, guessed defaults, fabricated parser results, or a gate promotion.
