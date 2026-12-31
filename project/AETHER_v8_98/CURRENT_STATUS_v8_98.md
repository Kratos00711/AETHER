# AETHER Current Status — v8.98

- Active branch: `current/v6.2`.
- Latest completed checkpoint: v8.98, parent v8.97.
- v8.98 added a source-level BEB/BFS3 native timing/counter audit and a controlled RSS sampler calibration.
- Calibration: 128 MiB touched child allocation held for 1.5 s; 25 ms nominal polling; 100 samples; sampled process-tree peak 232,116,224 bytes (221.36 MiB); child exit 0.
- No common native primitive computation counter was found in the inspected BEB/BFS3 interfaces. Native offline and experiment timing fields exist; exact normalization is documented.
- No new BEB-vs-BFS3 comparison was run. Existing pilots remain diagnostic and unmatched.
- S3 notation ambiguity, F6 generation, GAP-06 safe-sim discrepancy, and full 500-MDP reproduction remain open.
- No new uploads needed: BBRL source, main paper, S1/S2/S3 are integrated.
