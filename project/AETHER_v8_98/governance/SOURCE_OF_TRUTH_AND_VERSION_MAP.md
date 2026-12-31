# Source-of-truth and version map

## Active development decision

The active work is **AETHER v6**, with `current/v6.2/` as the active working package and v6.49 as the latest verified increment. This is a versioned development cycle. All subsequent fixes should be committed to a new v6.x snapshot with a change log, test report, hashes and explicit evidence classification.

## Source precedence by question

| Question | Canonical source | Do not substitute |
|---|---|---|
| Original P0–P11 implementation/results | `historical/main_P0-P11_TrackA/AETHER_Research/` | Track A interpretation or v6 rewrites |
| Track A v3 analysis/manuscript | `historical/main_P0-P11_TrackA/TrackA_v3/` | Track B results |
| Track B v4 frozen protocol/results | Frozen ZIP inside `historical/TrackB_release_v4/frozen/` plus matching release execution ledgers/reports | Earlier G1–G4 development repo |
| Earlier Track B G1–G4 design/audit state | `historical/TrackB_G1-G4/` | Track B v4 confirmatory claims |
| Current algorithms, tests, v6 development evidence | `current/v6.2/` | Older v6.0 or v6.1 packages |
| Exact uploaded source bytes | `source_archives/` | Reconstructed or renamed versions |

## Apparent conflicts resolved by version separation

### Track B G1

The G1–G4 repository records a development no-go for its then-current Arena-Deep testbed/method and states that no confirmatory roots were used there. The separate Track B v4 frozen release records a later, separately preregistered synthetic parity-task study with its own confirmatory result. These are not contradictory measurements of one unchanged experiment. Both must be reported with their version, benchmark and evidence class.

### Track B G4

The v4 release reports G4 passed for a restricted comparator set and explicitly excludes major literature baselines. The earlier G1–G4 repository reports overall G4 not passed because canonical BMPS, Dynamic VOC, IDS and independent BAMCP were absent. The correct combined statement is: v4's restricted audit passed; full literature-baseline coverage was not established.

### Track A versus Track B

Track A is a preregistered negative evaluation of the original framework with bounded positive E6 forgetting evidence. Track B v4 is a separate synthetic proof-of-mechanism. Track B must not be presented as retroactively repairing Track A's failed hypotheses.

### v6 versus all historical tracks

v6 is the active follow-on study. Its v6.2 status explicitly leaves G0–G6 incomplete/not passed as applicable. No v6 confirmatory seeds have been generated. Historical Track B v4 gate passes do not transfer to v6.

## Naming note

Older files may contain TRIAGE in historical filenames or package metadata. AETHER is the current project name. Preserve old names inside historical snapshots; use AETHER in new v6 documents and manuscript text. Do not globally rename historical source files because this would invalidate hashes and provenance.

## v6.44 active increment

The latest verified v6 development increment is v6.44. It executes a fresh-seed, checkpointed development replication at 96 independent worlds per depth×reward-model stratum. See root `CURRENT_STATUS_v6_44.md`, `current/v6.2/CURRENT_STATUS_v6_44.md`, and `current/v6.2/docs/UCT_Effort_Adjusted_Independent_Replication_v6_44.md`. The supplied v6.42 archive remains stale and its conversational numerical results remain excluded as UNVERIFIED; v6.43 documents that release-integrity issue. v6.44 does not promote any research gate or replace historical evidence.


## v6.49 active increment — non-oracle realized-return diagnostic

The latest verified increment is v6.49, documented in root `CURRENT_STATUS_v6_49.md` and `current/v6.2/CURRENT_STATUS_v6_49.md`. It adds an independent-evaluation-stream realized-reward diagnostic over the already verified v6.44 policy maps. It reuses v6.44 latent worlds and is therefore a development-only construct-validity audit, not an independent world replication. No UCT searches, confirmatory seeds, or gate promotions occurred. The full report is `current/v6.2/docs/UCT_Realized_Return_External_Outcome_Audit_v6_49.md`. The older `STATE.md` has been synchronized to v6.49; prior version entries remain as historical development log.

## v7.11 active engineering checkpoint

`current/v6.2` remains the active development branch. v7.11 adds family-specific spawn parity and a CPU-only serializable DQN worker; see `current/v6.2/CURRENT_STATUS_v7_11.md` and `current/v6.2/docs/review/AETHER_v7_09_v7_11_Spawn_Parity_and_Eligibility_Audit.md`. Corrected v7.08.1 remains the full-workspace preservation baseline, including historical Track A Git metadata. No historical P0–P11, Track A, Track B, or prior evidence was intentionally rewritten.
