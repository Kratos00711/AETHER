# AETHER v8.96 Continuation

Continue from the full v8.96 workspace. Active branch is `current/v6.2`; do not rewrite historical P0–P11 or Track A.

Read first:
- `AETHER_v8_96_BEB_Agent_and_Paired_Prior_Pilot.md`
- `CURRENT_STATUS_v8_96.md`
- `external_evidence/BBRL/native_pilot_v896/V8_96C_PAIRED_SEED_SUMMARY.json`
- `external_evidence/BBRL/native_pilot_v896/V8_96_PILOT_SUMMARY.json`

v8.96 ran BEBAgent (`beta=1.0`) on the exact v8.95 30-MDP test experiment per benchmark, with accurate and inaccurate offline priors. Within each benchmark, the prior pair used the same test experiment bytes and same run seed. Six conditions passed result integrity gates (30 MDPs, 30 reward vectors, 250 rewards each, gamma .95, horizon 250, safeSim true, no trailing bytes). Results are descriptive pilot diagnostics only, not a paper reproduction or inferential claim.

The runner used 90-second command wall limits and process-group cleanup. Peak RSS was not measured; add RSS sampling before scaling. The S3 statistical notation ambiguity remains unresolved and must not be silently settled.

Focused tests: `python -m pytest -q current/v6.2/tests -k 'bbrl or fdm'` → 349 passed, 910 deselected.

Next v8.97: add robust per-phase resource accounting including peak RSS; run a low-cost BFS3 or BAMCP pilot with source-verified CLI parameters; repeat common-test-MDP paired-prior checks; then decide whether to stage 500-MDP conditions. F6 remains incomplete. Preserve all raw logs and full-workspace ZIP on each substantive update.
