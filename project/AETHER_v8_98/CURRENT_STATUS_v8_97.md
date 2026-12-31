# AETHER Current Status — v8.97

- Parent: v8.96. Active line: `current/v6.2`.
- Historical P0–P11 and Track A remain frozen and preserved.
- Native BBRL BFS3 pilot completed for GC/GDL/Grid × accurate/inaccurate prior (six conditions), using `K=1`, `C=2`, `D=15`.
- Each prior pair reused the byte-identical v8.95 30-MDP test experiment for its benchmark.
- All 24 subprocesses exited successfully; all six results passed gates: 30 MDPs, 30 reward vectors, 250 rewards/vector, gamma .95, horizon 250, safeSim true, zero trailing bytes.
- Added sampled process-tree RSS and CPU accounting using psutil at ~25 ms polling. This is a sampled peak, not OS-exact high-water memory. Peak RSS for experiment-run phase: GC 3.24/3.34 MB, GDL 3.52/3.44 MB, Grid 5.92/6.09 MB (accurate/inaccurate; decimal MB rounded).
- Focused tests: 349 passed, 910 deselected.
- This is a low-parameter native pilot, not a paper reproduction, tuned comparison, or inferential result.
- S3 statistical notation ambiguity remains open. F6 remains incomplete. Next: fair protocol-matched BEB/BFS3 design, sampling sensitivity check, then assess 500-MDP readiness.
