# AETHER v8.61–v8.70 — Source, panel and execution admission

Date: 2026-12-05  
Active line: `current/v6.2`  
Parent: v8.60  
Scope: harden the path from external source artifacts to an admissible historical reproduction or prospective AETHER comparison. This batch adds validators and adversarial fixtures only. It does not retrieve unavailable artifacts, build native code, run benchmark experiments, or promote research gates.

## Ten integrated workstreams

1. **v8.61 — Immutable source identity.** Require the canonical `mcastron/BBRL` repository, a full lowercase 40-character commit SHA, an archive ref equal to that SHA, a SHA-256 archive digest, explicit GPL-2.0 declaration, and a digest for the exact license file. Mutable branch-only snapshots fail closed.
2. **v8.62 — Archive and extracted-tree integrity.** Added archive-byte SHA-256 verification and a deterministic file-by-file source-tree manifest. Symlinks are rejected; every regular file is recorded by relative path, byte size and SHA-256. The tree digest is over the canonical sorted file inventory.
3. **v8.63 — Supplement byte verification.** S2 and S3 are independently matched to their expected DOI identifiers. The validator requires local PDF bytes, PDF media type, `%PDF-` header, path containment and a matching SHA-256. A title/DOI citation alone is not byte verification.
4. **v8.64 — MDP panel split integrity.** Tuning and confirmatory MDP identifiers must be nonempty, unique and disjoint. The exact split is content-addressed.
5. **v8.65 — Run-record integrity.** Historical BBRL records reject more than one trajectory per method/MDP. Prospective AETHER records permit nested distinct trajectories but reject duplicate method/MDP/trajectory identities. All required methods must share the same MDP panel.
6. **v8.66 — Configuration freeze.** The frozen configuration must be selected on the tuning panel, explicitly record that confirmatory outcomes were not accessed, and bind to the exact panel-split digest.
7. **v8.67 — Resource protocol separation.** Historical records cannot claim an agent-side hard budget. Prospective matched-budget records require an enforced positive budget and a common budget value across methods. Timing validation does not certify measurement accuracy.
8. **v8.68 — Composite admission.** Source bytes, both supplements, panel, run records, configuration, resource protocol and a commit-matched native build are separate required components. Metadata-only source declarations and missing supplement bytes cannot satisfy artifact admission.
9. **v8.69 — CLI integration.** Added `tools/audit_bbrl_execution_admission_v870.py` to produce a component-level audit and a fail-closed composite decision.
10. **v8.70 — Adversarial regression and release.** Added synthetic tests for hash tampering, branch-only source, missing/invalid supplements, traversal, overlapping panels, duplicate trajectories, panel mismatch, confirmatory peeking, mismatched budgets and non-automatic authorization.

## Source recovery result in this batch

The publisher article confirms the canonical BBRL repository in its Data Availability statement and identifies BBRL as a C++ library. The GitHub REST metadata and direct S2/S3 PDF endpoints could not be opened through the available retrieval route in this batch. The v8.60 archive contains no native BBRL source checkout or S2/S3 PDF bytes. Therefore:

- no immutable source commit was newly pinned;
- no exact upstream source archive was acquired or hashed;
- no S2/S3 PDF bytes were acquired or hashed;
- no native build or native execution occurred;
- no native CLI or algorithm parity is claimed.

This is a recorded acquisition limitation, not evidence that the upstream artifacts do not exist.

## What the new validators establish

They establish whether supplied bytes and declared records satisfy explicit identity, integrity and protocol invariants. They do not establish:
- that a supplied commit is the paper's historically used revision;
- that the independent Python implementations match the upstream C++ implementation;
- that resource measurements are accurate merely because fields are present;
- that an experiment was authorized or scientifically confirmatory;
- that any G0–G6 gate has passed.

The composite status `READY_FOR_MANUAL_REVIEW` is deliberately not an execution authorization. Even a fully populated manifest leaves `execution_authorized=false`.

## Validation performed

- **74 focused tests passed** across six modules: new v8.61–v8.70 admission tests plus existing v8.51–v8.60 protocol audit, v8.29–v8.50 statistical guardrails, v8.00 reproducibility, v8.04 evidence ledger and v8.07 paired-panel modules.
- CLI smoke produced the expected `BLOCKED` decision for the deliberately incomplete source/supplement/native-build fixture (exit code 2 is the documented blocked result).
- Python source compilation passed; all three newly added JSON diagnostics parsed. A full-tree scan found one pre-existing zero-byte historical placeholder (`historical/TrackB_release_v4/execution/logs/confirmatory_console.json`); it was preserved byte-for-byte and not treated as a new diagnostic.
- The full repository suite was not run.
- No benchmark experiment, tuning sweep or confirmatory run was executed.

## Outstanding scientific blockers

1. Retrieve exact S2 and S3 PDF bytes and verify DOI, file identity and SHA-256.
2. Pin an immutable BBRL commit and retrieve the exact source archive.
3. Verify the extracted source tree, exact GPL license text and build graph.
4. Resolve the Generalised Chain FAQ versus Appendix B discrepancy against the original distribution fixture.
5. Verify the original exporter and native CLI semantics.
6. Build and execute source-pinned native code after manual review and explicit authorization.
7. Run a preregistered reproduction and independent evaluation only after the relevant gates and authorization are satisfied.

## Gate status — unchanged

G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.
