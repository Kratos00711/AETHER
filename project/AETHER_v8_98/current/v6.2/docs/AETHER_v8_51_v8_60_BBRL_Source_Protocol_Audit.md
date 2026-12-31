# AETHER v8.51–v8.60 — Source-aware BBRL protocol audit

Date: 2026-12-05  
Active line: `current/v6.2`  
Scope: source-aware interpretation of the published BBRL experimental protocol and an admission checker for future reproduction manifests. No experiment was run.

## Ten integrated workstreams

1. **v8.51 — Article protocol extraction.** Recorded article-supported protocol facts separately from supplement/native-source evidence.
2. **v8.52 — Inferential unit.** The article's CLI example specifies `--n_simulations_per_mdp 1`; this supports one trajectory per sampled MDP in that documented design, with MDP-level pairing/independence as the analysis unit.
3. **v8.53 — Paired-panel invariant.** Paired algorithm comparison must use the same sampled MDP identities; matching only sample counts is insufficient.
4. **v8.54 — Computation-protocol distinction.** The article states no computation budget is given to agents; offline and online times are measured and analyzed afterwards.
5. **v8.55 — Historical versus prospective comparison.** Added explicit modes: `historical_bbrl` and `aether_budget_matched`. AETHER's enforced wall-clock/compute-budget comparison is a prospective extension, not faithful historical protocol reproduction.
6. **v8.56 — Configuration-selection audit.** The article describes reasonable parameter grids and selecting the best average-performing agent under constraints. Confirmatory evaluation must not select the winner on the same confirmatory panel; tuning and confirmation panels must be separate.
7. **v8.57 — Significance/equivalence boundary.** Failure to reject a difference-test null is not evidence of equivalence; equivalence requires a justified margin and a dedicated procedure.
8. **v8.58 — Source/supplement admission.** S2/S3 titles and DOI identifiers are confirmed from the article page, but exact PDF bytes remain unverified. No native commit or archive hash is claimed.
9. **v8.59 — Protocol manifest checker.** Added fail-closed validation and a CLI; the checker only validates declared design, never establishes native parity or gate passage.
10. **v8.60 — Integration and release.** Added evidence JSON, comparison matrix, blocked fixture, tests and continuation record.

## Article facts verified from the publisher article

- The experiment-creation CLI example sets `--n_mdps N` and `--n_simulations_per_mdp 1`.
- The article stores offline learning time and trajectory-level computation times.
- The article explicitly says no computation budget is given to agents; algorithms run as long as necessary and elapsed time is analyzed afterwards.
- It describes testing reasonable parameter values/all combinations, filtering agents by time constraints, selecting each algorithm's best-average agent, then forming a list of agents not significantly different using a paired sampled Z-test.
- Supporting Information S2 is titled “MDP distributions in detail”; S3 is titled “Paired sampled Z-test”. The article page exposes their DOI links.

Publisher source: https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0157088 (Sections 3.2, 4, 5.1–5.2 and Supporting Information).

## Important implication for AETHER

A strict fixed wall-clock budget for every method is scientifically reasonable for AETHER's decision-computation question, but it is **not** the original BBRL paper's execution protocol. We must keep two tracks distinct:

- **Historical reproduction:** one trajectory per MDP as documented, offline/online times measured, no agent-side hard budget, retrospective time-frontier analysis; only claim fidelity after exact source/supplement conformance.
- **AETHER prospective comparison:** enforce matched resource budgets, define phase-aware accounting, use a frozen configuration selected on a separate tuning panel, and evaluate on a disjoint confirmatory MDP panel.

Do not present the second as exact BBRL reproduction. It is an explicit methodological extension.

## Selection and inference warning

The article describes parameter-grid evaluation and selecting the best average-performing agent under constraints before paired testing. If a new study selects the best configuration and reports its confirmatory test on the same MDP panel, selection-induced optimism can invalidate nominal inference. The new manifest checker blocks that pattern and requires a distinct tuning panel for grid selection. This is a prospective safeguard; it is not an accusation that the published study is invalid.

Likewise, a nonsignificant paired difference test does not establish equivalence. Any equivalence claim needs a domain-justified margin and a suitable equivalence test/interval.

## Validation

- 11 focused protocol-audit tests.
- Historical protocol declaration passes only as `PROTOCOL_DECLARED_NOT_SOURCE_CONFORMANT` when required design declarations are present.
- Inconsistent trajectories, unmatched MDP panels, hard-budget mislabelling, confirmatory-panel reuse and unsupported equivalence claims fail closed.
- This is a manifest audit, not an experiment or native conformance test.
- Full repository suite not run.

## Outstanding blockers

1. Exact S2 and S3 PDF bytes and SHA-256 hashes.
2. Immutable BBRL commit and exact source archive.
3. Native build and execution.
4. GC FAQ/Appendix B distribution discrepancy resolved against original fixtures.
5. Native exporter parity for reward/time statistics.
6. Explicitly authorized, preregistered reproduction and independent confirmatory evaluation.

## Gate status — unchanged

G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.
