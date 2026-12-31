# AETHER Continuation State — v9.13

## Project state
- Active branch remains `current/v6.2`.
- Preserve all historical/frozen P0–P11, Track A, Track B v1–v4, and BBRL evidence. Do not rewrite historical source or old raw outputs.
- Current audit folder: `current/v6.2/publication/v9_13_independent_scientific_audit/`.

## Corrected Track B v4 findings
- Original G1/H2 policy evaluators and G4 depth-3 evaluator used latent true quality rather than the observed screen. Do not reuse those affected estimates as public-observation policy results.
- Corrected protocol and G4 addendum are separate from the original preregistration; corrected runs are a prospective internal replication, not retroactive original confirmation and not an unaffiliated external replication.
- Fresh seed manifests are saved and hash-bound to their protocols/addenda. Never regenerate seeds when rerunning; use existing manifests.
- Five corrected raw outcomes and corrected G4 output reproduced byte-for-byte in separate clean-room directories.
- Corrected numerical results and claim traceability are in `results/independent_replication_summary.json`, `results/V9_13_STATISTICAL_AND_ESTIMAND_AUDIT.json`, and `V9_13_EVIDENCE_AND_CLAIM_REGISTER.json`.

## Gate status
1. Internal clean-room reproducibility: pass; external lab reproduction pending.
2. Statistical audit: computational checks pass; independent statistician review pending.
3. Technical audit: internal math/code checks pass; domain expert review pending.
4. Research integrity: partial; authorship, declarations, IP and institutional approvals are author-owned.
5. Publication compliance: blocked until target venue is selected.
6. Final release: internal package ready; rights clearance and DOI/persistent public archive pending.

## Next actions
1. Have an unaffiliated researcher rerun the corrected package and sign off on the raw-to-paper reconciliation.
2. Have an independent statistician review the G1/H2 exact-binomial sensitivity intervals, paired bootstrap, t-tests, and Holm family.
3. Have a metareasoning expert review the Bellman formulation, information boundary, allocation baseline, and novelty positioning.
4. Select the journal/conference and apply its exact format, anonymity, checklist, and supplement rules.
5. Obtain final author order/contributions, funding/conflict statements, institutional IP and public-release approval.
6. Do not include BBRL BEB/BFS3 findings in Track B v4; that separate matrix remains unexecuted.

## Reproduction
See `current/v6.2/publication/v9_13_independent_scientific_audit/README_REPRODUCE.md`.
