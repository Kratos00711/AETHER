# AETHER v8.93 — BBRL Source Archive / Commit Provenance Closure

Date: 2026-12-05  
Parent: v8.92  
Active development line: `current/v6.2`

## Executive result

**Archive-to-commit metadata linkage: PASS.** The uploaded `BBRL-master.zip` contains the full commit SHA `5bc9913f022973dee8b5890fbae15edb900fdb0f` in its ZIP archive comment. This exactly matches the public GitHub commit URL. The GitHub commit page identifies the commit as an update to `README.md` adding the BBRL `2.0` changelog section. The uploaded source tree's README contains that same 2.0 section, and the source tree contains the announced feature families.

**Qualification:** this closes the prior question of which commit the uploaded archive declares itself to represent. It is not a signed-tag attestation. The public page is a commit page, not proof of a signed or formally published release tag. We therefore record commit-level provenance as PASS and signed release/tag attestation as OPEN.

## Evidence

| Check | Result | Evidence |
|---|---|---|
| ZIP integrity | PASS | `zipfile.testzip()` returned no corrupt member |
| Embedded commit SHA | PASS | ZIP comment exactly equals `5bc9913f022973dee8b5890fbae15edb900fdb0f` |
| Public commit identity | PASS | [GitHub commit](https://github.com/mcastron/BBRL/commit/5bc9913f022973dee8b5890fbae15edb900fdb0f) |
| Release-note identity | PASS | Commit diff adds the `2.0` README changelog section; [raw README at commit](https://raw.githubusercontent.com/mcastron/BBRL/5bc9913f022973dee8b5890fbae15edb900fdb0f/README.md) |
| 2.0 feature consistency | PASS | Uploaded tree contains `ANNAgent`, `EAgent`, `--sl_samples_generation`, `--new_agent_factory`, and bundled FANN source references |
| Signed tag/release attestation | OPEN | No signed tag or formal release asset has been independently verified in this audit |

## Archive fingerprints

- Source archive: `external_evidence/BBRL/BBRL-master.zip`
- ZIP comment: `5bc9913f022973dee8b5890fbae15edb900fdb0f`
- SHA-256: `88b0365eb6fe6e49bf8070a107eea03dc663bc62778a2725d9ad8b3fbe5016af`
- ZIP entries: 349
- Extracted source files: 298

The ZIP comment is archive metadata and can be altered by repackaging; therefore the conclusion is carefully scoped to the uploaded archive's declared commit identity, corroborated by public commit metadata and matching source features. A future independently downloaded GitHub commit archive can be compared file-by-file for stronger byte/tree verification.

## Native reproduction status

The v8.91 C++11 compatibility-shim build remains a compilation result, not a benchmark reproduction. No empirical result is promoted here. The next stage must define and run protocol-matched experiments with explicit seeds, distributions, priors, horizons, agent parameters, computation budgets, and raw outputs.

## Regression validation

Command: `python -m pytest -q tests -k 'bbrl or fdm'`  
Result: **335 passed, 910 deselected in 7.88s**.

## Decision

- Close: archive-to-commit metadata linkage.
- Keep open: signed release/tag attestation; full native empirical reproduction; independent baseline comparison.
- Preserve: historical P0–P11 and Track A; active branch `current/v6.2`.
