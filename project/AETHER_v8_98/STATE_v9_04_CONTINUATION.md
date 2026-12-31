# AETHER continuation state — v9.04

Resume from this full workspace. Active branch is `current/v6.2`; preserve frozen P0–P11 and Track A evidence. Latest completed version is v9.04.

## v9.04 additions
- `current/v6.2/src/aether_v6/bbrl_native_beb_v904.py`
- `current/v6.2/tests/test_bbrl_native_beb_v904.py`
- `external_evidence/BBRL/native_pilot_v897/v904_native_beb_smoke/`
- `CURRENT_STATUS_v9_04.md`

## Native BEB smoke
GC / BEBAgent / beta=1.0; offline seed 904001; run seed 904002; one thread. Four native stages all exit 0. Parsed result admitted with 30 MDPs, 30 reward vectors, 250 rewards each, gamma .95, horizon 250, safe simulations true, zero trailing bytes. Native serialized elapsed field 115.7109375 s; not independently sampled wall-clock.

## Tests
21 new tests passed. Focused suite: 434 passed, 910 deselected. Compileall passed.

## Next: v9.05
Build the reproducible experiment matrix: condition registry, unique IDs, seed ledger, paired prior/environment definitions, randomized order, duplicate prevention, immutable input hashes, resumability, incomplete-run rejection, aggregate manifests, and reproducibility audit. Do not treat v9.03 BFS3 and v9.04 BEB smoke runs as paired data; their run seeds differ.

## Open scientific blockers
S3 notation ambiguity; F6 timeout; historical GAP-06; no shared native computation counter. Full confirmatory and independent reproduction remain pending.
