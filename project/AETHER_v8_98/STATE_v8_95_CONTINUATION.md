# AETHER v8.95 Continuation

Continue from full workspace v8.95. Active branch remains `current/v6.2`; preserve frozen P0–P11 and Track A.

Read:
- `AETHER_v8_95_BBRL_30_MDP_Pilot_and_F6_Cost_Audit.md`
- `CURRENT_STATUS_v8_95.md`
- `external_evidence/BBRL/native_pilot_v895/PREREGISTRATION_v895.md`
- `external_evidence/BBRL/native_pilot_v895/PILOT_SUMMARY_v895.json`

v8.95 ran a preregistered 30-MDP-per-benchmark execution/serialization pilot for GC, GDL, Grid with RandomAgent. All 90 MDPs passed parser gates; 30 reward vectors per benchmark, 250 rewards each, γ=.95, T=250, safeSim=true, no trailing bytes. This is not empirical agent comparison or paper reproduction.

Keep GAP-06 explicit: script-faithful mode serializes safeSim=false; corrected controlled mode passes `--safe_simulations` at experiment creation and serializes true. v8.95 uses corrected controlled mode only.

F6 remains incomplete. Source enumerates Σ(14^k,k=1..6)=8,108,730 token sequences. Prior 120s and 240s attempts timed out. Do not synthesize a replacement F6.

Focused tests: `python -m pytest -q current/v6.2/tests -k 'bbrl or fdm'` → 346 passed, 910 deselected.

Next: (1) inspect/configure a nontrivial paper-core agent; (2) run one controlled agent pilot per benchmark; (3) verify accurate/inaccurate prior pairing on common test MDPs; (4) implement per-run resource ceilings/provenance; (5) only then stage the 500-MDP conditions. Preserve all raw artifacts and full workspace ZIP on each substantive update.
