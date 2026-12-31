# AETHER v6.68 — Continuation State

**Active line:** `current/v6.2`  
**Base:** complete v6.67 integrated workspace.

1. Read `CURRENT_STATUS_v6_68.md` and `docs/review/AETHER_v6_68_Baseline_Execution_Instrumentation.md`.
2. Instrumentation adapters are development measurement wrappers, not canonical algorithm certification or matched-resource results.
3. Posterior draws count scalar Beta variates; DP states are actual memoized states; DQN counts come from the implementation's own training/evaluation outputs.
4. Peak RSS/GPU memory are deliberately missing pending isolated-process/external measurement.
5. No paper-scale or confirmatory runs, h=25 DP sweep, or gate promotion.
6. Next: add isolated subprocess memory/time harness and instrument BO/tuning workloads; then run only synthetic parity tests before any authorized benchmark.
