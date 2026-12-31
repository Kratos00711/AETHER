# AETHER v6.50 — Independent predictive-value study design audit

**Date:** 3 December 2026  
**Classification:** documentation/design audit; development-only; no new experimental data.

## Work completed

- Inspected v6.49 source, raw JSON and report.
- Clarified candidate-leaf outcome aggregation and the distinction between a benchmark-standardized diagnostic and deployed-policy value.
- Specified candidate-leaf-level analysis, explicit context weighting, and separate conditional-diagnostic versus cost-adjusted operational estimands.
- Required charging all eight UCT replicas for disagreement acquisition.
- Proposed a pilot-derived fixed evaluation budget to control Uniform-cell Monte Carlo error.
- Specified grouped world-level validation with fold-model refitting inside bootstrap replicates.
- Specified historical-development, fresh-development and locked-confirmatory data roles.
- Added power/sample-size and multiplicity requirements.

Full design: `current/v6.2/docs/Independent_Predictive_Value_Study_Design_Audit_v6_50.md`.

## Execution and evidence

- No new worlds or UCT searches.
- No new evaluation episodes.
- No confirmatory seeds or seed manifest.
- No v6.49 numerical results or historical evidence modified.
- No research gate promoted.
- Full integrated test suite: NOT RUN for this documentation-only increment; prior v6.49 suite status remains NOT VERIFIED.

## Gate status

- G0: OPEN — independent human review outstanding.
- G1: NOT PASSED.
- G2: OPEN / incomplete.
- G3: OPEN / not demonstrated.
- G4: OPEN / NOT PASSED.
- G5: OPEN / incomplete.
- G6: NOT FROZEN.

## Next

Obtain written independent statistical review of the v6.50 design. Resolve blocking comments before fresh development-world generation. No confirmatory seeds until G0–G5 pass and G6 is hash-frozen.
