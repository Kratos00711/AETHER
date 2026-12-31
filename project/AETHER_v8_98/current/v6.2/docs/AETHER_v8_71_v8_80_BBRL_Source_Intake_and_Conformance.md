# AETHER v8.71–v8.80 — BBRL source and supplement intake

Date: 2026-12-05  
Active line: `current/v6.2`  
Parent: v8.70

## Ten workstreams

1. Canonical repository identity pinned to `https://github.com/mcastron/BBRL`.
2. Candidate release tag `2.0` selected from the public repository's latest-release metadata; this is a candidate, not historical-revision proof.
3. Acquisition plan resolves the release tag to a full 40-character commit SHA through GitHub's commit API.
4. Archive retrieval is requested by immutable commit SHA, never by mutable branch name.
5. ZIP intake verifies CRC and rejects traversal, multiple roots, symlinks, duplicate paths and excessive expansion.
6. Extracted source tree receives per-file SHA-256 and a canonical tree digest; the intake record independently re-extracts the archive and requires tree equality.
7. GPL-2.0 license text and exact license-file digest are checked.
8. S2/S3 are downloaded from their DOI-bound PLOS supplementary endpoints and checked for PDF signature, size and SHA-256.
9. Provenance record captures release metadata, commit API, archive URL, final supplement URLs, retrieval time and all hashes.
10. Offline adversarial tests validate intake behavior; native build and parity remain separate manual gates.

## Public-source facts established

The PLOS article identifies S2 as “MDP distributions in detail” and S3 as “Paired sampled Z-test”, with their exact DOIs. It states that the BBRL experiment file is generated with `--n_mdps <N> --n_simulations_per_mdp 1`; the historical design therefore has one simulation per sampled MDP. The article links the canonical `mcastron/BBRL` repository and describes it as a C++ open-source library. The GitHub repository page lists release 2.0 dated 2016-02-18 and GPL-2.0. These public facts do not establish that tag 2.0 was the exact revision used to produce every published result.

## Acquisition attempt in this environment

The current runtime cannot resolve `github.com` or `journals.plos.org` from the container. GitHub API, Git clone, and direct PLOS S2/S3 requests therefore could not retrieve artifact bytes. The web-accessible GitHub repository page and PLOS article were inspected, but the exact source archive and supplement PDFs were not obtained. The network-enabled acquisition script is included for execution in a connected environment.

## Run in a network-enabled environment

From `current/v6.2`:

```bash
python tools/acquire_bbrl_source_bundle_v880.py --tag 2.0 --output artifacts/bbrl_source_intake_v880
```

The script writes `BBRL_SOURCE_INTAKE_v880.json`, the immutable-commit ZIP, extracted source tree, and S2/S3 PDFs. It returns exit code 2 on incomplete acquisition. Do not change the tag to `master` or another branch for a reproducibility claim.

## Interpretation boundaries

- A tag is resolved to a commit SHA at acquisition time; the commit SHA, not the tag name, is the immutable source identity.
- The source snapshot must still be manually compared with the paper's methods, release history and original output semantics before designating it the historical implementation.
- The PDF check validates signature and minimum size, not semantic correctness or complete PDF parsing. Review S2/S3 content before using their details.
- This batch does not build or execute native BBRL, establish native parity, resolve the GC discrepancy, run experiments, or authorize confirmatory work.
- Historical BBRL retrospective timing remains distinct from AETHER's prospective matched-budget extension.

## Validation scope

Focused tests cover safe extraction, CRC, path traversal, root ambiguity, archive/tree mismatch, PDF signatures, license verification, commit formatting and candidate-release labeling. No network acquisition succeeded in this runtime. Full repository tests were not run.
