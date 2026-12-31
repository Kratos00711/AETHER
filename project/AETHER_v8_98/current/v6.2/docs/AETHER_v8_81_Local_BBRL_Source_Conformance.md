# AETHER v8.81 — local BBRL source conformance admission

Date: 2026-12-05  
Active line: `current/v6.2`  
Parent: v8.80

## Objective

The previous checkpoint prepared immutable upstream acquisition but could not retrieve bytes because the runtime's DNS resolver could not resolve GitHub or PLOS. This checkpoint makes the next step executable against a locally supplied or later-acquired archive. It does not substitute synthetic fixtures for upstream source.

## Ten workstreams

1. **Safe archive handoff:** reuse the v8.71 extractor with CRC, traversal, symlink, duplicate, root, file-count, and expansion checks.
2. **Independent tree identity:** compute a canonical source-tree digest and retain the archive SHA-256 separately.
3. **Fail-closed provenance binding:** require a valid intake record whose archive digest and tree digest match the exact supplied bytes; require a full immutable commit SHA and retrieval metadata.
4. **License inventory:** record GPL-2.0 text evidence and exact file digest, without treating a filename as proof.
5. **Agent declaration inventory:** record lexical hits for BFS3Agent, SBOSSAgent, and BEBAgent; missing names remain explicit and may require human mapping.
6. **CLI-option navigation:** preserve every lexical `--delta` and `--C` occurrence with path, line, and file digest; this does not prove active parser registration or independent storage.
7. **Build-graph reconnaissance:** inventory CMake files, lexical dependency/target references, CI files, and submodule metadata.
8. **Native-conformance gating:** compose a blocked/ready-for-manual-review plan; SBOSS parser source evidence remains independently required.
9. **Supplement role separation:** optional S2 and S3 inputs are validated independently and never silently swapped; current checks remain signature/size/hash only.
10. **Machine-readable audit:** emit a deterministic JSON report with explicit claims and non-claims; no build or experiment is triggered.

## Validation performed

- Six new tests cover the local audit's fail-closed behavior and strict output.
- The new six tests plus eight v8.71–v8.80 intake tests: 14 passed.
- BBRL-focused test selection: 232 passed, 927 deselected.
- New module and CLI compiled; CLI help was exercised.
- Parent v8.80 manifest rechecked after restoring cache/bytecode side effects: 4,402 entries, 0 missing, 0 modified.

## What remains unverified

No real upstream source archive or supplements were available. The new auditor was not run against canonical source bytes. The class names and CLI spellings are lexical navigation targets, not assumed source truth. No CMake configure, compiler, native test, parser test against upstream, semantic parity, or reproduction was performed. A successful v8.80 artifact intake would prove byte/provenance consistency, not that the selected release generated the paper's historical results.

## Command

```bash
python tools/audit_bbrl_local_bundle_v881.py SOURCE.zip \
  --intake-record BBRL_SOURCE_INTAKE_v880.json \
  --s2 S2.pdf --s3 S3.pdf --output bbrl_local_conformance_v881
```

Omit `--intake-record` when provenance has not been independently established; the report will remain unverified and blocked.
