# AETHER Current Status — v8.94

- Active development line: `current/v6.2`; historical P0–P11 and Track A remain frozen/preserved.
- Parent checkpoint: v8.93.
- BBRL protocol reconstructed from article + S1/S2/S3 + BBRL 2.0 Lua configs + CLI manual.
- Script-faithful benchmark matrix: GC/GDL/Grid × accurate/inaccurate; 500 MDPs/condition; one trajectory/MDP; γ=0.95; T=250; one thread; compressed; refresh 60s; backup 900s.
- Important source/script defect: `--safe_simulations` is consumed by `newExperiment()` but the checked-in generator omits it at experiment creation and passes it only during `run_experiment`; native source does not override the serialized setting. Script-generated experiment files therefore have safeSim=false. Corrected safe diagnostics pass the flag at creation and verify safeSim=true.
- Open protocol discrepancies: historical seed omitted; paper horizon formula vs Lua T=250; full trajectories disabled in reference output; safe-simulation wiring mismatch. F5 cardinality mismatch resolved at count level: seeded F5 generator produces 1210 entries, matching paper, though historical membership is unknown.
- Formula generation with seed 894200: F2=12, F3=43, F4=226, F5=1210. F6 generation exceeded 120s and 240s caps; recorded as TIMEOUT.
- Native controlled smoke: GC + RandomAgent; corrected safe one-MDP and three-MDP diagnostics pass. Three-MDP result has 3 MDPs, 3 reward vectors, 250 rewards each, nextMDP=3, safeSim=true.
- No 500-MDP run or full parameter-grid reproduction claimed.
- Focused regression: 343 passed, 910 deselected.
- Next: resolve/explicitly accept script safety defect; assess F6 generator performance; run preregistered 30-MDP pilot before 500-MDP conditions.
