# AETHER Current Status — v8.96

- Parent: v8.95. Active development line: `current/v6.2`.
- Historical P0–P11 and Track A remain frozen and preserved.
- Native BBRL BEBAgent pilot completed using `beta=1.0`, a registered paper parameter value.
- Six conditions completed: GC/GDL/Grid × accurate/inaccurate offline prior.
- Each prior pair reused the byte-identical v8.95 30-MDP test experiment file and identical run seed within benchmark.
- Accurate priors: GC/GDL/Grid distributions. Inaccurate priors: official bundled UGC/UGDL/UGrid distributions.
- All six commands exited 0; all six results passed parser gates: 30 MDPs, 30 reward vectors, 250 rewards/vector, gamma .95, horizon 250, safeSim true, zero trailing bytes.
- Descriptive means (accurate vs inaccurate): GC 41.4582 vs 39.0778; GDL 2.8948 vs 2.9487; Grid 5.9909 vs 0.2409. Pilot only; no inferential claims.
- Paired run wall times: GC 0.132/0.150 s; GDL 0.200/0.195 s; Grid 2.810/2.248 s (accurate/inaccurate).
- Resource limit: 90-second wall timeout with process-group cleanup. Peak RSS not measured; resource accounting remains incomplete.
- Focused tests: 349 passed, 910 deselected.
- Full paper reproduction not completed. Next: add RSS sampling, then low-cost BFS3/BAMCP pilot and repeat paired-prior gates before staging 500-MDP conditions.
- F6 remains incomplete from v8.95; no substitute formula set generated.
