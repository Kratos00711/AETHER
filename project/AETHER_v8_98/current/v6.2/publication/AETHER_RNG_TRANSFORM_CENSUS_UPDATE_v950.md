# RNG transform census update (v9.50, 2026-12-07)

The active-source AST inventory was rerun after adding the development resource runner and aggregate power utility. It scanned **314 Python files**, found **76 transform expressions across 47 files** (11 XOR-only, 1 mixed, 64 arithmetic/bitwise), with **0 parse errors**. This is a static census, not a lineage/collision/disjointness proof.

## Increment since v9.46

- `tools/run_bmps_resource_parity_pilot_v950.py` (8af78e3d8d54cf5f52eff2268dc0b9483c67e2029cf424c4b7dedecd5ce94c6b): 1 transform(s): line 134: `seed_base + rep * 3`.
- `tools/run_trackb_v4_variance_pilot_v947.py` (98c891a7b9abb6f1c078e080dba37a8b60235311c57b0a20e3d5e9081a31fedd): 1 transform(s): line 30: `BASE_SEED+i`.

The BMPS resource runner’s `seed_base + rep * 3` maps caller-supplied fixed synthetic values into distinct role roots in its development manifest; it screens exact literals and its result records confirmatory authorization false. The Track B v947 pilot’s `BASE_SEED+i` is likewise fixed development-root allocation. Both are classified as development-only source expressions, not evidence of historical ownership. The earlier 74 candidates are present unchanged in this census.

P7 remains open: this update does not bind every expression to historical manifests/receipts, prove derived-stream disjointness, establish runtime reachability for all launchers, or provide a cross-host registry.
