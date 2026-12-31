# v9.14 RNG review crosswalk against current v6.2

**Classification:** static inventory reconciliation. No experiment script was run and no seed was allocated. This crosswalk does not establish runtime reachability, seed use, stream disjointness, migration safety, or independent review.

## Reconciled counts

| Inventory | Findings |
|---|---|
| v9.14 `rng_review_v914.json` | Its `reviewed_scripts_total` field is 38; the artifact lists 20 automated seed-token candidates and contains 5 entries under `manual_reviews`. It does not enumerate 38 manual source reviews; the JSON explicitly says other automated candidates were not re-reviewed by hand. |
| Current v6.2 launcher inventory | 17 direct-RNG source files / 51 API callsites; 24 seed-keyword handoff files / 36 callsites; six sources overlap, for 35 unique source files. |
| Name overlap | 19 of the current 35 are in v9.14's automated candidate list. Four of those 19 have a v9.14 manual review; 15 do not. One additional current file (`gaussian_kg_policy_development_v761.py`) has a v9.14 manual review but is not in its automated list. Thus 20 current files have some v9.14 candidate/manual signal and 15 are absent from both lists. One v9.14 automated candidate (`bandit_tree_environment_v6_24.py`) is absent from current v6.2. |

All five v9.14 manual-review paths are present in the current branch, but those were same-project/tooling reviews, not independent reviewer sign-offs. The four manual reviews inside the automated list are: `run_bamcp_double_loop_development_v767.py`, `run_bamcp_double_loop_protocol_sweep_v769.py`, `run_bayes_rl_baseline_smoke_v778.py`, and `validate_bamcp_double_loop_v765.py`. The fifth is the Gaussian-KG development diagnostic, which the candidate review discusses separately from its automated token list.

The current scanner records seed-related handoffs to libraries, Python `random.Random`, transforms, and per-call source hashes, expanding the old review's coverage. Its results remain static triage: each of the 35 candidates still lacks a static manifest/preflight signal at the main guard, but that does not prove confirmatory execution or actual bypass behavior.

## Machine-readable evidence and next action

`AETHER_v9_14_RNG_REVIEW_CROSSWALK.json` stores the exact path sets, current source hashes and callsite counts. P7 remains open. RNG owner should review the 15 current-only candidates first, then reconcile the 15 automated-overlap sources lacking v9.14 manual review, preserve the five prior same-project reviews as historical notes, and trace actual launch/runtime paths. Independent RNG lineage/disjointness review is still required.
