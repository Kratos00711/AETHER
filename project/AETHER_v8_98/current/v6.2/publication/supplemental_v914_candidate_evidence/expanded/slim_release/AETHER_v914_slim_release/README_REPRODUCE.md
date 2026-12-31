# AETHER v9.14 slim release package

**Contents**
- `trackB_v4_corrected_replication/`: corrected Track B v4 replication code, seed manifests, raw outputs, audit tests.
- `trackB_v4_frozen_source/`: the original frozen Track B v4 source, a byte-identical copy of the historical release.
- `trackA_evidence/`: Track A confirmatory raw outputs (phase 9), analysis ledger (phase 10), preregistration and test log.
- `v9_14/`: exact-value module, frozen v9.14 protocol and hash, S1/S2 results, timing harness, RNG review record, S4/S5/S6/E6 documents, new tests.

**Reproduce:** `bash reproduce.sh` (Python 3.12+; installs numpy, scipy, matplotlib, pytest). It re-runs the corrected replication and the S1/S2 analyses, compares every output file to the shipped copy by SHA-256, and runs the new and audit tests.

**Not included / not claimed:** the 13 torch-dependent tests of the full workspace suite; the workspace-level RNG-inventory tests (they need the full workspace); any external-lab reproduction; faithful dynamic VOC and BMPS comparators; an external testbed; timing on a second machine.
