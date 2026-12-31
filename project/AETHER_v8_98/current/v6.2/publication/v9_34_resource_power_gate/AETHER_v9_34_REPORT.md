# AETHER v9.34 report

This increment adds prospective resource-accounting, Monte Carlo decision, and power-analysis rules. It intentionally does not claim resource measurement parity, final sample-size adequacy, or protocol freeze.

- Existing paired runner audit: process CPU and end-to-end wall time span both methods; do not attribute these values to either method. Per-method phase wall times exist; RSS/GPU and other counters may be unavailable.
- MC proposal: candidate ladder 512/2,048/8,192; 8,192 proposed as a hard ceiling; unresolved near-ties are explicitly reported. Stability/equivalence threshold remains unfrozen.
- BMPS: 2,000 paired episodes remains provisional; no final power result because delta_min and eligible blinded variance are not frozen.
- Track B: power remains blocked pending independent-root variance and delta_min.
- No seed inventory, seed generation, confirmatory run, or external review is claimed in this increment.

See `AETHER_v9_34_RESOURCE_MC_POWER_ADDENDUM.md` and `V9_34_GATE.json`.
