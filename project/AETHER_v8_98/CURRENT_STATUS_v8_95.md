# AETHER Current Status — v8.95

- Active development line: `current/v6.2`; historical P0–P11 and Track A remain frozen/preserved.
- Parent checkpoint: v8.94.
- BBRL paper protocol reconstructed from article, S1–S3, bundled BBRL 2.0 configs, and CLI manual.
- GAP-06 retained: reference Lua script places `--safe_simulations` at run stage, but native source consumes it at experiment creation. Script-faithful (`safeSim=false`) and corrected controlled (`safeSim=true`) modes are explicitly separated.
- Preregistered v8.95 pilot completed: GC/GDL/Grid × 30 MDPs each, RandomAgent, one trajectory/MDP, γ=.95, T=250, one thread, safe simulations true, explicit preregistered seeds.
- All 90 MDPs parsed; each benchmark has 30 MDP records, 30 reward vectors, 250 rewards/vector, nextMDP=30, safeSim=true, and no trailing bytes. All commands exited 0.
- Pilot classification: execution/serialization validation only; not comparative evidence and not paper reproduction.
- Descriptive means: GC 29.6437; GDL 2.8616; Grid 0.1503. Do not compare these RandomAgent pilot values with paper optimized-agent results.
- F6 source generator enumerates 8,108,730 token sequences through size 6 (14-symbol alphabet); prior 120s and 240s attempts timed out. F6 remains incomplete.
- Focused tests: 346 passed, 910 deselected.
- Next: nontrivial paper-core agent pilot, accurate/inaccurate prior pairing, strict resource/provenance controls, then staged 500-MDP runs.
