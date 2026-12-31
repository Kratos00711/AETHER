# Bandit RNG lineage review (development audit)

**Branch:** `current/v6.2`  
**Scope:** `src/aether_v6/bandit_experiment.py`, `src/aether_v6/bandit_pipeline_v681_v682.py`, and `src/aether_v6/bandit_baselines.py`.  
**Classification:** static source review only; no bandit episode or comparison was run for this review.

## Observed stochastic channels

| Channel | Current derivation | Use | Finding |
|---|---|---|---|
| Latent Beta-Bernoulli world | `default_rng(seed)` | Draws latent arm probabilities | One integer seed currently serves as world identity. |
| Policy stream | `default_rng(seed ^ 0xBADC0DE)` | Thompson sampling and randomized IDS action choice | XOR is a deterministic transform, not an ownership or disjointness proof. |
| Per-decision posterior integration seed | `(seed + t * 104729) & 0xffffffff` | IDS/V-IDS Monte Carlo posterior samples; passed for every method | Arithmetic transform is narrowed to uint32 and can collide across roots/steps. No owner registry is consulted. |
| Environment reward | `blake2b(f"{seed}:{t}:{arm}")` mapped to a uniform | Common potential reward per root, time, arm | Deterministic keyed outcome; its key space and cross-family ownership are not represented by the manifest registry. |

The instrumented adapter preserves the legacy episode's semantics and current tests compare outputs exactly. Its execution context hashes a development seed/world description, but the adapter still derives all four channels from the raw `seed`; the context hash is not an RNG binding.

## Safe disposition

No migration is claimed. A correct manifest-bound design needs an explicit panel-level world identity shared across methods, with method-specific policy streams and registered posterior-integration handoffs. Requiring a separately issued environment root per method would silently destroy common-world pairing; reusing the current one-shot manifest purpose would violate the service's purpose-uniqueness rule. The runner/API contract must therefore first represent a shared world object or immutable potential-outcome artifact, and declare which roots may be intentionally shared. Only then can the streams be migrated without changing the estimand.

Until that contract is implemented and tested, these functions remain development comparators with legacy deterministic derivations. They are not approved confirmatory launchers. This review does not establish that any seed family collided, was reused, or reached a confirmatory run.

## Required next work / owner

**Owner: RNG and bandit runner maintainers.** Define a panel manifest with (a) one common immutable world root/artifact, (b) method-specific policy roots, (c) per-method/per-step posterior-integration roots or registered uint32 seeds, and (d) registry identity and collision scope. Preserve the current output-equivalence test as a historical-compatibility test, add synthetic manifest integration tests that verify same-world pairing and method-stream separation, then trace actual launchers/runtime. Independent RNG review must inspect the design and emitted registry receipts before P7 can close.

## Evidence hashes

SHA-256 values for the three reviewed source files are recorded in `AETHER_STAGE2_GATE_EVIDENCE_INDEX.json` under the P7 gate source list and in the root final integrity manifest. Refresh those records whenever the sources change.
