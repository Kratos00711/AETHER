# AETHER v8.21–v8.24 — BBRL Appendix Reconstruction

**Primary source:** Castronovo, Ernst, Couëtoux & Fonteneau (2016), *Benchmarking for Bayesian Reinforcement Learning*, PLOS ONE 11(6), e0157088. DOI: https://doi.org/10.1371/journal.pone.0157088. Author manuscript PDF: https://orbi.uliege.be/bitstream/2268/185881/1/BBRL.pdf.

## v8.21 — Appendix B benchmark definitions

Reconstructed the GC, GDL and Grid Dirichlet/FDM transition-weight tensors from Appendix B of the author manuscript. These values are concentration weights, not normalized transition probabilities. Tensor order is explicitly `[state, action, successor]`.

- GC: 5 states × 3 actions × 5 successors. The Appendix B state-5 row is `[1,1,0,0,1]`.
- GDL: 9 × 2 × 9.
- Grid: 25 × 4 × 25, one-based paper state labels mapped by `n(i,j)=5(i-1)+j`; action order up/down/left/right. The goal-adjacent moves from (4,5) down and (5,4) right reset to (1,1) and reward 10.

**Important discrepancy:** the earlier FAQ-derived v8.15 fixture records GC row 5 as `[1,0,0,0,1]`, while Appendix B records `[1,1,0,0,1]`. Both source-specific records are preserved. The paper appendix was not used to rewrite the FAQ transcription. This discrepancy must be resolved against native source/distribution files before any parity claim.

## v8.22 — Paired sampled Z-test

Appendix C defines paired differences on the same N sampled MDPs, with `d_i=R_A(M_i)-R_B(M_i)`, `H0: μ_d=0`, `Hα: μ_d>0`, and `Z=mean(d)/(σ_d/sqrt(N))`. For 95% one-sided confidence it gives critical value 1.645. The implementation reports a conventional sample-standard-deviation mode and a separate literal reading of the displayed dispersion equation.

**Source ambiguity:** Appendix C prints `1/N * sum((mean_d-d_i)^2)` while describing it as a standard deviation estimate, then uses `σ_d` in the standard error. The printed expression is a variance, not a standard deviation. We do not silently repair it. The conventional mode uses sample SD; the literal mode exposes the paper's printed mean-square expression as the denominator quantity. This is an audit comparison, not a claim that either reproduces the original BBRL implementation.

The paper's wording “accept H0” is rendered as “fail to reject” in code; non-significance is not proof of equality. The test is one-sided and directional: swap A/B to test the opposite direction.

## v8.23 — Evidence reconciliation

The main paper's Appendix B supplies complete formal GC/GDL/Grid parameter definitions and Appendix C supplies the paired Z-test. The paper landing page confirms S2 is “MDP distributions in detail” and S3 is “Paired sampled Z-test”. However, the S2/S3 PDF bytes were not obtained: this runtime could not resolve `journals.plos.org`. Therefore this batch uses the author manuscript appendices, not the supplement PDFs themselves. The audit records this limitation.

## v8.24 — Integration and admission status

Added cross-source discrepancy reporting, machine-readable evidence, CLI utilities and focused regression tests. No upstream BBRL commit was resolved; DNS failure also prevents source archive acquisition. No C++ build, native execution, native parity, benchmark experiment, tuning, confirmatory run or gate promotion occurred.

## Validation

Focused tests and static checks are recorded in `BBRL_APPENDIX_AUDIT_v824.json` and `CURRENT_STATUS_v8_24.md`. Full repository test suite was not run.

## Gates

G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.
