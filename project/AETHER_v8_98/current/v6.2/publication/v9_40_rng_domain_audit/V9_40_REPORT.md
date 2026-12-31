# AETHER v9.40 — RNG domain and derived-seed audit

## Decision

**BLOCKED — static source inventory improved; global RNG-domain disjointness remains unproven.** This release does not generate seeds, execute experiments, or authorize Stage 3.

## Static inventory scope

- Python files encountered: 262
- AST RNG/seed callsite records: 268
- Parse failures: 0
- Scope: `src/`, `scripts/`, `tools/`, and retained v9.17 Track B confirmatory Python code.

Callsite counts by provisional classification:

- `BMPS_development_protocol_or_runner`: 69
- `development_or_audit_launcher`: 3
- `historical_confirmatory_or_pilot_code`: 16
- `library_or_experiment_code_not_proven_reachable`: 180

## Findings

1. **BMPS protocol partitioning:** `bmps_protocol.py` derives proposal, train, selection, and test streams from a root `SeedSequence`. It materializes train, selection, and test episode seeds as uint32 values and checks duplicates within each partition and across those three partitions. This is a useful local collision guard, not a global namespace guarantee.
2. **Optimizer randomness:** the Gaussian-process optimizer uses `random_state = root_seed + iteration`, a separate pathway not included in the episode-seed collision sets and not represented as a child `SeedSequence` stream.
3. **Paired development runner:** v920/v921 use distinct BMPS and candidate child streams but reduce each policy call to uint32 decision seeds. The runner does not explicitly reject numeric collisions within or across the two methods. Distinct parent streams do not mathematically prohibit a finite-width output collision.
4. **Other reductions:** BMPS diagnostic and stability code also reduce child streams to uint32. Collision checking is not uniform across these utilities.
5. **Historical confirmatory analysis:** v9.17's retained confirmatory runner uses fixed bootstrap RNG seed `917206`. This is analysis-resampling randomness, not an episode root; it must be inventoried under a separate role.
6. **Transformed seeds:** XOR and arithmetic seed derivations elsewhere in the library mean distinct ledger roots can still produce equal or related effective seeds. Root-value disjointness is necessary but insufficient.
7. **Reachability:** AST callsite presence does not prove a callsite is active or executed. Dynamic imports, notebooks, shell entry points, dependency internals, and runtime branch coverage remain outside this scan.

## 32-bit collision implications

For independent uniform draws in a 32-bit space, the birthday approximation gives:

| Draws | Probability of at least one collision |
|---:|---:|
| 1,000 | 0.012% |
| 2,000 | 0.047% |
| 5,000 | 0.291% |
| 10,000 | 1.157% |
| 17,000 | 3.308% |
| 20,000 | 4.550% |

These are theoretical probabilities, not observed collisions. The BMPS protocol's explicit partition collision checks detect realized duplicates for its generated episode-seed lists and abort. The paired development runner does not yet have an equivalent check.

## Required remediation

- Keep root seed entropy and spawn-key lineage in structured records for every stream role.
- Replace uint32 handoff with a reproducible child-stream interface where possible; otherwise collision-check all derived decision seeds across both methods and all registered runs.
- Include optimizer `random_state`, bootstrap resampling, data shuffling, and other non-episode randomness in role-specific provenance.
- Reconcile XOR/arithmetic transformations against all historical seed ledgers and record the transformation function/version.
- Require frozen manifest IDs and role-bound roots at launcher entry; development launchers must not accept arbitrary confirmatory roots.
- Add runtime lineage logging and tests for duplicate effective seeds, cross-role collisions, and disallowed root-role combinations.
- Obtain independent review before confirmatory seed generation.

## Gate

- Static source inventory: completed within declared scope.
- BMPS protocol partition collision checks: source-verified.
- Paired-runner cross-method collision checks: absent.
- Global root and transformed-seed disjointness: not established.
- Runtime lineage: not captured.
- Confirmatory seeds generated: no.
- Experiments run: no.
- Stage 2 frozen / Stage 3 authorized: no.
