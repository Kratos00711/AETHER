# AETHER Current Status — v9.08

- Active branch: `current/v6.2`.
- Latest checkpoint: v9.08.
- Completed final-roadmap versions: v9.03–v9.08 (6 of 10).
- Remaining planned versions: v9.09–v9.12.
- 500-MDP scope: resolved as 500 MDPs per experiment from the BBRL 2.0 reference Lua configs; article Section 4 defines N but does not itself print the numeric 500.
- Native 500-MDP experiment artifacts: GC/GDL/Grid, all parsed and validated.
- Native RandomAgent GC 500-MDP infrastructure smoke: passed (500 reward vectors × 250 rewards).
- New v9.08 tests: 25 passed; focused BBRL/FDM/resource regression: 527 passed, 910 deselected; compileall passed.
- 12-condition BEB/BFS3 matrix: planned, hash-bound, not executed.
- S3 paired-Z notation ambiguity: open; sensitivity utilities do not claim exact S3 reproduction.
- GAP-06 safe-simulation script mismatch: preserved; controlled reruns explicitly set safe simulations at experiment creation.
- F6 formula-generation timeout: remains open.
- No compute-normalized BEB/BFS3 claim: shared native work counter remains unavailable.
- Track A and P0–P11 remain frozen historical evidence.
- No upstream BBRL source or original binaries modified.
