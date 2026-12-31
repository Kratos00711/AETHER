# AETHER v9.37 — Active candidate-runner RNG lineage trace

## Decision

**BLOCKED — static development-runner lineage is clearer, but confirmatory seed-domain disjointness is not established.** This release traces the concrete v9.20/v9.21 paired development runner and its immediate policy call sites. It does not claim to trace every historical launcher or prove runtime execution. No seeds were generated and no experiment was run.

## Concrete call path

1. Entry function: `run_paired_development_episode_instrumented` in `src/aether_v6/bmps_paired_resource_runner_v921.py`. It accepts one caller-supplied integer `seed`.
2. Root split: `SeedSequence(int(seed)).spawn(4)` creates world, potential-outcome, BMPS-decision, and AETHER-candidate child streams.
3. World stream: `default_rng(world_ss)` samples latent arm probabilities `theta ~ Beta(1,1)`. These latent values are evaluator-only for scoring.
4. Potential-outcome stream: `default_rng(potential_ss)` generates the arm-by-pull Bernoulli potential-outcome matrix shared by both methods. This is intentional common-random-number coupling at the environment level.
5. Separate policy streams: each method constructs its own `default_rng` from its designated child stream. Each loop iteration draws a uint32 `decision_seed`; this derived integer is passed to the method-specific decision function.
6. BMPS branch: calls `bmps_multi_action(..., seed=decision_seed, ...)` in `bmps.py`. The decision routine constructs its own generator from that decision seed for Monte Carlo posterior draws.
7. Candidate branch: calls `choose_aether_bmps_action(..., seed=decision_seed, ...)` in `aether_bmps_adapter_v919.py`. The adapter spawns child streams for current-value and per-arm action-value sampling.
8. Both policies consume the same pre-generated potential outcomes when selecting the same arm/pull index, but their decision randomness is intentionally separated by child stream.

The v9.20 uninstrumented runner has the same four-way root split and shared-world coupling. The v9.21 runner adds phase/resource records; it does not change the seed ownership scheme.

## RNG ownership table

| Stream | Owner | Purpose | Coupled across methods? |
|---|---|---|---|
| Root seed | Caller | Episode-level root | Same root for paired methods |
| `world_ss` | Runner | Latent arm probabilities | Shared world |
| `potential_ss` | Runner | Potential outcomes | Shared potential-outcome table |
| `bmps_ss` | Runner | BMPS decision-seed sequence | No |
| `aether_ss` | Runner | Candidate decision-seed sequence | No |
| Decision seed | Per-method loop | One policy call's MC seed | No by construction, but numeric collisions are not explicitly rejected |
| Adapter children | AETHER adapter | Current/action-value Monte Carlo draws | Internal to each adapter call |

## Critical limitations

- This is a **development-only paired runner**, explicitly labelled `development_pairing_smoke_not_confirmatory`; it is not an approved Stage 3 launcher.
- No authoritative Stage 3 root-seed registry or disjoint reserved seed namespace is wired into this runner. A caller can supply any nonnegative integer.
- `SeedSequence.spawn` gives deterministic child streams from a root; it does not prove that two independently selected roots from different ledgers are disjoint.
- The runner does not record child `spawn_key` values or a full per-decision seed lineage in its output. Reconstructing the complete realized lineage from an output record alone is therefore impossible.
- The derived uint32 decision seeds are not collision-checked. Their parent streams differ, but a finite-width integer collision is theoretically possible.
- `bmps.py` and the adapter contain additional RNG construction sites used by other functions; the trace here follows only the calls reachable from this runner's two policy calls, not all module functions.
- `bmps_protocol.py` and `bmps_pipeline_v691.py` implement a distinct protocol/pipeline seed hierarchy. They are listed in the source manifest but are not proven reachable from the paired development runner.
- Static import/call review is not a runtime trace. No candidate runner was executed for this audit.

## Required changes before confirmatory authorization

1. Freeze a reserved root-seed namespace after reconciling all historical and development ledgers.
2. Add explicit `SeedSequence` lineage logging: root identifier, entropy representation, spawn keys, stream role, per-call child index, and derived decision seed (or a reproducible digest if raw values should not be logged).
3. Add collision checks for derived decision seeds within and across the registered confirmatory block, or avoid collapsing child streams to 32-bit integers.
4. Make the confirmatory launcher accept only a frozen manifest ID and validate role/disjointness before any random draw.
5. Add tests proving that development, validation, and confirmatory roots cannot be mixed by configuration.
6. Independently reproduce the v9.17 archive-scan disjointness claim and resolve unreadable/unsupported archive members.
7. Obtain independent review before seed generation.

## Gate

- v9.20/v9.21 paired development runner call path: statically traced.
- Shared environment coupling and separate policy child streams: source-verified.
- Adapter child-stream structure: source-verified.
- Runtime execution trace: not performed.
- Global root-seed disjointness: not established.
- Confirmatory seed generation: not performed.
- Experiment execution: not performed.
- Stage 3 admission: **blocked**.
