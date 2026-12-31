# AETHER v6.86 Continuation State

- Active branch: `current/v6.2`.
- Base: v6.82 complete workspace.
- Current checkpoint: v6.86.
- v6.83: VOC source/semantics and measurement audit.
- v6.84: canonical static/dynamic VOC episode adapter at `src/aether_v6/voc_pipeline_v683_v684.py`.
- v6.85: conditional `PhaseCall.when` execution; skipped phases are not timed or recorded.
- v6.86: tests, docs, status, gate ledger, README, execution log and manifests synchronized.
- Bandit family (v6.82) and Gaussian-tree VOC family (v6.84) have development-level pipeline integrations.
- 70 selected regression tests passed; compileall passed; AST 169; JSON 1,261.
- Isolated resource-harness/resource-sampling tests were interrupted after the execution window; NOT VERIFIED. Full integrated suite NOT RUN/NOT VERIFIED.
- No new seeds, benchmark-scale work, confirmatory runs, tuning or gate promotions.
- Preserve P0–P11, Track A, Track B and all historical raw evidence.
- Gates unchanged: G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.
- Next: audit BAMCP/UCT, explicitly separating canonical finite-horizon UCT, root-sampled BAMCP and noncanonical hierarchical UCB.
