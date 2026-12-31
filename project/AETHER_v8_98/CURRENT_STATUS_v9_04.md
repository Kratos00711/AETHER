# AETHER current status — v9.04

- Active branch: `current/v6.2` (preserved)
- Latest completed version: `v9.04`
- v9.04: native single-condition BEBAgent GC smoke, beta=1.0; all four native stages exit 0; parser/admission passed (30 MDPs, 30 reward vectors, 250 rewards/vector, gamma .95, horizon 250, safe simulations true, zero trailing bytes).
- Tests: 21 new tests passed; focused regression 434 passed, 910 deselected; compileall passed.
- Classification: plumbing smoke only; not a comparative or paper-level result.
- Remaining final versions: v9.05–v9.12 (8 versions).
- Persistent blockers: S3 notation ambiguity, F6 timeout/incomplete, historical GAP-06, and no validated shared native BEB/BFS3 computation counter.
- No full 500-MDP paper protocol or compute-normalized BEB/BFS3 comparison has been completed.
