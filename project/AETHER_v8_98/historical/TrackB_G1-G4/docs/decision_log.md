# Track B decision log

## 2026-11-30 — Adopt Full-Scope Master Prompt v2
- Decision: v2 is the controlling execution plan and supersedes earlier Track B execution/sprint prompts.
- Reason: explicit user instruction and prompt declaration.
- Effect: continue from `STATE.md`; do not require the literal `GO CONFIRMATORY` phrase. Stage 6 remains gated by scientific freeze and integrity checks, not by a second permission phrase.

## 2026-11-30 — R_comp estimand
- Decision: exact Bayes-adaptive DP on small instances; independently evaluated high-budget reference planner on large instances.
- Reporting: large-instance values are reference-relative gaps unless a valid certificate/bound exists.

## 2026-11-30 — Human review
- Decision: no independent human reviewer is available in this execution context.
- Reporting: G0-AI only; no claim of expert sign-off. Prepare a reviewer package in Stage 8.

## 2026-11-30 — Primary testbed
- Decision: new Arena-Deep family; T1 retained as a calibration asset only after semantic equivalence is demonstrated.
- Reason: the current T1 repeated-game structure does not by itself establish the multi-step information-gathering necessity required by G1.

## 2026-11-30 — G1 and G3 margins
- Decision: predeclare `delta_nec=0.02` and `delta_head=0.01` normalized regret units in `gate_spec.md` before any corresponding gate run.
- Reason: minimum practically meaningful differences are fixed a priori rather than selected from observed gate outcomes.
- Caveat: G1 and G3 have not been run; these values are not evidence of power.

## 2026-11-30 — Development/confirmatory separation
- Decision: no confirmatory seed roots, manifest, or configs are created until Stage 5 freeze. Existing dev artifacts remain classified as development-only.
