# Active seed-root ownership crosswalk — v9.46 continuation

**Scope:** two formula families contextualized against the v9.35 literal inventory and current source/results. This is partial ownership reconciliation, not global collision or disjointness certification.

## Exact source-hash joining

The current transform catalog contains 45 source files. Forty-three match their source SHA-256 in the older v9.35 seed inventory; `bmps_protocol.py` and `full_pipeline_bootstrap_v659.py` changed since that inventory and are excluded from old literal-source joins. Across the 43 hash-matched transform sources, the inventory has 34 explicit seed-literal occurrences (20 distinct values) in 16 files. The inventory is text/key based and predates the latest source changes; its matches are candidate ownership evidence only.

## Reconciled: v6.38 and v6.40 bootstrap reuse

Both development analyses declare that they replay v6.37's deterministic world/search seed design. Their source uses the exact same condition bootstrap formula: `63800000 + depth*100000 + model_index*10000 + grid_index*100`, with depths 3/4, two model indices and three grid indices. Each uses that seed for correlation bootstrap and `seed+1` for slope bootstrap. That is 24 distinct condition/bootstrap seed inputs per script, identical across v6.38 and v6.40.

The same v9.35 exact literal `63800000` appears in only those two current sources. Their existing outputs show identical point estimates and bootstrap intervals for all six depth-3 conditions; other estimates differ where v6.40 analyzes the expanded visitation statistics. None of the 24 derived seed values appears as an exact seed literal in the v9.35 text inventory. Ownership is therefore recorded as intentional shared resampling within related development replays. These results are not independent replications, and the consumed roots are unavailable for a new independent stream. Result artifacts do not cryptographically bind themselves to a source hash.

## Reconciled with caveat: VOC UCT calibration 100–107

The v6.26 script's eight-iteration loop passes seeds `100..107`; its existing development output records all eight. The literal inventory finds 100 and 101 in other contexts. Those hits include unit tests, the calibration output, and a historical G1 `bootstrap_ci(seed=101)` default. Inspection of G1’s main path shows both calls explicitly override that default with 2026/2027, so 101 is not consumed by that path. A read-only source/result assertion verified the eight reported v6.26 seed values, the G1 override, matching v6.38/v6.40 formulas, and identical overlapping depth-3 results. This is a useful example of a literal overlap that does not establish runtime seed reuse. The 100–107 family remains recorded as consumed development provenance and should not be reused prospectively.

## Still open

This resolves two examples only. The other transform candidates still need owner-manifest mapping, actual consumer-width/modulo analysis, historical result/receipt checks, derived-value collision analysis and independent review. The full seed inventory does not record every runtime handoff. P7 remains open; no seeds or experiments were generated or run.

Machine-readable formulas, exact literal hits, source hashes and limitations are in `AETHER_ACTIVE_SEED_ROOT_OWNERSHIP_CROSSWALK_v946.json`.
