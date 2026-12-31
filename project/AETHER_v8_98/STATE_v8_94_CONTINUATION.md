# AETHER v8.94 Continuation

Continue from full workspace v8.94. Active branch remains `current/v6.2`; preserve historical P0–P11 and Track A.

Read `AETHER_v8_94_BBRL_Paper_Protocol_Reconstruction_and_Pilot_Readiness.md`, `CURRENT_STATUS_v8_94.md`, and `current/v6.2/experiments/BBRL_PAPER_PROTOCOL_v894.json`.

Native build and pilot evidence are under `external_evidence/BBRL/native_pilot_v894/`. A corrected one- and three-MDP safe-simulation pilot passed after passing `--safe_simulations` to `--new_experiment`. The three-MDP parser confirms positional MDP/reward alignment. Do not call these empirical benchmark results.

Formula-generation artifacts for F2-F5 are under `external_evidence/BBRL/formula_generation_v894/`; F6 generation timed out at 120s and 240s and must be treated as incomplete.

Critical issue: reference scripts place `--safe_simulations` in makeRE run args, but native source consumes it only in newExperiment; makeInit omits it. Preserve this script/source mismatch as GAP-06. Corrected safe-mode diagnostics should remain separately labeled from script-faithful reproduction.

Next: (1) decide the protocol mode for safe simulation (strict script-faithful vs corrected intended safety); (2) investigate F6 generation cost or use exact pre-generated formula artifact if found; (3) preregister a 30-MDP seeded pilot, then scale to 500 MDPs only after result parsing, resource controls, and statistical protocol are locked.

Focused tests: `python -m pytest -q tests -k 'bbrl or fdm'`; current v8.94 result 343 passed, 910 deselected.
