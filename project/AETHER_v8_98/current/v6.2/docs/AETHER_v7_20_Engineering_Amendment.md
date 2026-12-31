# AETHER v7.20 Engineering Amendment

## Scope
This amendment advances the development infrastructure from v7.19. It does not change the THINK–PROBE–ACT algorithm, the regret decomposition, comparator definitions, registered hypotheses, seed manifests, confirmatory evidence, or scientific gates.

## Spawned DQN repeatability
The DQN worker was already import-path serializable and CPU-only. v7.20 exercises it through the actual `spawn` adapter twice using identical worker specifications and execution context. Equality is checked for algorithm outputs and native-work counters; timing equality is intentionally not required. This does not establish CUDA determinism, cross-platform bitwise identity, or performance parity.

## Evaluation-contract preflight
A draft contract can now be checked before an isolated family worker starts. The preflight verifies canonical integrity and declared method membership, and explicitly rejects any requested confirmatory stage. It performs no seed allocation. It is opt-in at the generic family-dispatch boundary; experiment entry points not routed through that dispatcher are not automatically protected.

## Cost-model review
A structured review record captures:
- cost-model and evidence artifact identity;
- reviewer identifier and explicit approval/rejection/revision decision;
- assumptions and native-unit definitions;
- sensitivity scenarios;
- applicability scope and timestamp.

The record checksum detects accidental or unauthorized content edits. It is not a digital signature, does not authenticate reviewer identity, and does not establish that assumptions are defensible. An approved record only allows its evidence digest to be carried into the v7.19 evaluation contract. The underlying artifact still requires independent scientific inspection.

## Lifecycle evidence
`validate_recorded_lifecycle_phases()` checks that each required declared phase has a finite, nonnegative measurement in a completed resource record. The repeatability tests call it for all family fixtures. A populated field is necessary evidence of instrumentation, but not sufficient evidence that phase boundaries are complete or that work units are comparable.

## Validation and limitations
See `CURRENT_STATUS_v7_20.md` for exact counts and the mixed-subset timeout. All collected tests were executed successfully across smaller partitions/files, but one combined run timed out and the full suite is not verified as one clean invocation. No confirmatory runs or scientific gate changes occurred.
