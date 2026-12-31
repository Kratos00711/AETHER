# Historical P5 chunk exclusion note

The files in `archive/phase5/legacy_dev_chunks_excluded/` are retained for audit history but are not inputs to the final sustained P5 aggregate.

The first sustained chunk set recorded runner SHA-256 `4c99ba6afe0816efc2c22f5357c543fc81f9fbc159f590ef709942ef16835c9a`. The precision-extension chunks and final regenerated baseline set recorded runner SHA-256 `3eab5baefef674b8b8c7709fc253b4027ba47e7d68f00b98bc5219fecf0b3698`. Although the allocator, P4 policy, Arena-N and configuration hashes matched, the runner source hashes differed. The earlier runner source snapshot was not available for a complete semantic diff, so the chunks were not pooled. Baseline blocks were regenerated under the latter single runner revision.

The final aggregate reads only `results/phase5/dev_chunks_final/` and `results/phase5/wallclock_chunks/`. This exclusion is deliberate provenance hygiene, not a result-based exclusion.
