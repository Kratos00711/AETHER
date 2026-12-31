# AETHER continuation state — v8.86

Continue from the complete v8.86 workspace ZIP. Active development remains `current/v6.2`. Preserve every historical/frozen P0–P11, Track A, Track B, and prior checkpoint artifact byte-for-byte.

## v8.86 additions
- Directly inspected the PLOS article HTML for *Benchmarking for Bayesian Reinforcement Learning* (DOI `10.1371/journal.pone.0157088`).
- Added a structured, paper-grounded inventory of Random plus seven methods: ε-Greedy, Soft-max, OPPS-DS, BAMCP, BFS3, SBOSS, BEB.
- Captured article-visible parameter grids, three benchmark dimensions/topologies, FDM accurate/inaccurate setup, one trajectory per sampled MDP, horizon truncation tolerance, offline/online timing, per-trajectory time records, and time-bound selection workflow.
- Added fail-closed validator and focused tests.
- Preserved the SBOSS δ rendered ambiguity (`1e-3 n 1e-4`) instead of silently normalizing it.

## Evidence boundaries
- Article HTML is inspected. Article descriptions are not source-code evidence.
- S1/S2/S3 PDF bytes remain unavailable; exact pseudocode, detailed FDM vectors and S3 test formula are not verified from supplements.
- BBRL 2.0 archive and full commit SHA remain unavailable. No C++ parser, CMake graph or license bytes inspected.
- No native build, native sentinel test or algorithm parity claim.
- Runtime DNS resolution for GitHub and PLOS hosts failed in this batch; web-accessible PLOS article HTML was usable.

## Research controls
- Historical BBRL reproduction remains distinct from prospective AETHER matched-information/computation/wall-clock experiments.
- No confirmatory N=500 runs, tuning campaign, paper drafting or gate promotion without explicit authorization.
- G0 open; G1 not passed; G2/G3/G4/G5 open or incomplete; G6 not frozen.
- Full repository suite not run.

## Next consolidated batch
1. Obtain original S1/S2/S3 PDF bytes; verify the SBOSS δ grid and inspect the paired sampled Z-test details.
2. Retrieve immutable BBRL 2.0 source pinned to a full commit SHA.
3. Inspect SBOSS parser option mapping/defaults, CMake graph, dependencies and exact license bytes.
4. Perform isolated native build and parser sentinel test only after source admission.
5. Design source-to-Python differential tests without conflating historical and prospective protocols.
