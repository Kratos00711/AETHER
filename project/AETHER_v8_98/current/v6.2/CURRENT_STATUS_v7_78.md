# AETHER v7.78 — Current Status

**Date:** 5 December 2026  
**Active branch:** `current/v6.2`  
**Parent:** v7.73  
**Increment:** v7.74–v7.78 independent BEB/SBOSS/BFS3 reference ports

## Completed

- v7.74 source audit: public metadata checked for Guez BAMCP and BBRL repositories; source checkout unavailable in runtime; no code copied; no C++ parity claim.
- v7.75 BEB-KN: independent implementation of Kolter–Ng Eq. (1), state-action bonus `beta/(1+alpha_0(s,a))`, posterior-mean MDP value iteration and observed-transition update.
- v7.76 SBOSS: Algorithms 9–10 pseudocode port with mean-MDP drift trigger, Dirichlet row samples, merged action MDP, value iteration and explicit action projection.
- v7.77 BFS3/FSSS: Algorithms 6–8 bounded pseudocode port with posterior-sampled model, C branching, K rollouts, bounds and optimistic successor expansion.
- v7.78 shared 100-step development smoke for BAMCP, BEB-KN, SBOSS and BFS3 on Double-loop.

## Important comparator distinctions

- Kolter–Ng BEB state-action bonus and BBRL 2016 transition-specific bonus are distinct formulations. The latter remains unimplemented because zero-count/prior-pseudocount handling is not sufficiently specified in the paper pseudocode.
- BBRL 2016's FDM distribution benchmark (Generalised Chain, Generalised Double-Loop, Grid; accurate/inaccurate prior; offline learning and test MDPs) is distinct from Guez et al.'s fixed BAMCP domains. No results are pooled.
- SBOSS/BFS3 implementations are independent bounded Python ports from pseudocode, not author C++ parity.
- Sparse prior hyperparameters for Guez Grid/Maze remain unresolved; these methods are not declared eligible on those domains.

## Validation

- New focused tests: 9 passed.
- Combined focused tests: 30 passed.
- 100-step development smoke completed for four methods.
- Full suite not run to completion; no full-suite pass claim.

## Preservation

Baseline v7.73 archive contains 4,011 files. Missing previous files: 0; modified previous files: 2 (root README and active-package README); new files: 11 (excluding preservation manifest); historical/source-archive modifications: 0. Final workspace: 4,023 files including the manifest. Full comparison is recorded in `WORKSPACE_MANIFEST_DELTA_v7_73_to_v7_78.json`.

## Gates

G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.

No confirmatory seeds, confirmatory experiments, tuning campaigns, gate promotions or paper drafting. Track B v4 remains frozen; historical P0–P11 and Track A evidence remain unchanged.

## Next

- Obtain actual source checkout and inspect author implementation details.
- Resolve BBRL BEB transition-bonus prior-count semantics.
- Implement exact BBRL FDM benchmark distributions and offline/test protocol.
- Reproduce Guez fixed-domain full-horizon planning-time sweeps.
- Recover exact sparse prior configuration before Grid/Maze comparator panels.
