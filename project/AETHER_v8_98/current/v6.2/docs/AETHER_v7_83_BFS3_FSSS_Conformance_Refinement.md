# AETHER v7.83 — BFS3/FSSS conformance refinement

**Parent:** v7.82  
**Active branch:** `current/v6.2`  
**Date:** 5 December 2026

## Source basis

This checkpoint uses the accessible full author manuscript *Benchmarking for Bayesian Reinforcement Learning*, Appendix A, Algorithms 6–8. The separate PLOS S1/S2/S3 supplementary PDF endpoints were attempted but did not open in this runtime. The manuscript's pseudocode is the inspected source; no C++ implementation or binary is claimed.

Source locations:
- BFS3/FSSS Algorithms 6–8: https://orbi.uliege.be/bitstream/2268/185881/1/BBRL.pdf, PDF pp. 28–30, extracted lines 1513–1602.
- BBRL protocol and offline/online timing: same PDF, pp. 3–8, lines 148–187 and 223–300.

## Audit finding carried forward

The v7.74–v7.77 Python BFS3 port kept child upper/lower bounds inside each parent node. Appendix A uses depth-indexed state bounds `U_d(x)` and `L_d(x)`. A bound update for a state at a particular depth should therefore be visible to every parent that references that same depth-state pair within the same FSSS search. The old port did not guarantee that propagation.

A second lifecycle distinction is now explicit: Algorithm 6 invokes `FSSS(y,d,t)` for each of the `C` root successor samples. The v7.83 reference creates an independent FSSS tree for each root successor sample, runs `K` rollouts per call (`t=K`), and passes the configured depth `d` directly to FSSS. The old v7.74–v7.77 implementation is preserved unchanged as `bfs3_v782` for paired diagnostics.

## New implementation

Added `src/aether_v6/bayes_rl_bfs3_conformance_v783.py`:
- samples one posterior model per planning call;
- samples root successors from the posterior-mean MDP;
- creates an independent FSSS tree per root successor sample;
- shares `U_l(x), L_l(x)` bounds by `(depth,state)` inside each FSSS call;
- samples `C` transitions for every action at a newly visited node;
- chooses the optimistic action and expands the successor maximising `(U-L) * N`;
- records node-cap events and bound updates explicitly.

The hard node cap is an engineering safety control and remains a deviation whenever reached. The implementation is still an independent pseudocode port, not author C++ parity.

## Paired development comparison

Added a separate v7.83 runner comparing `bfs3_v782` and `bfs3_v783` on identical ordered sampled test-MDP fingerprints. The small-N smoke covers GC, GDL and Grid under accurate and inaccurate prior cases: 6 suites, 2 MDPs per suite, 2 implementations, 24 trajectories total, horizon 6. This only checks integration and paired-world reproducibility; it is not a performance experiment and no statistical ranking is reported.

## Validation

- v7.83 BFS3 conformance tests plus v7.82 analysis, comparator and FDM regressions: 48 passed.
- Six-suite paired version smoke: completed; all ordered MDP fingerprints matched.
- No node cap was reached in the small-N v7.83 smoke.
- Full integrated test suite was attempted but timed out at approximately 57% after 300 seconds; no failures were observed before timeout. It remains unverified.

## Remaining blockers

- Obtain and pin the BBRL C++ repository commit, then compare source implementation and runtime semantics.
- Confirm the per-root-successor FSSS tree lifecycle and bound initialization against the exact author implementation, not only the paper pseudocode.
- Recover separate S1/S2/S3 PDFs if a reliable route becomes available.
- Keep BEB transition-count zero semantics unresolved until author evidence is available.
- Offline agent artifact serialization and author-code offline timing parity remain incomplete.

No confirmatory experiment, N=500 evaluation, tuning campaign, gate promotion, or manuscript claim is authorized by this development checkpoint.
