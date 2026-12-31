# AETHER Track B v4 — pre-run gate specification

**Frozen:** 30 November 2026, before generating v4 development seeds and before running v4 gate experiments.
**Track:** independent redesign v4. No v1–v3 Track B result is pooled with v4.
**Evidence type:** development only. Passing v4 development gates does not constitute confirmatory results.

## G1 — multi-step computation necessity

- **Estimand:** expected normalized terminal decision accuracy on a single project with one screen plus two diagnostic computations (three query units total).
- **Candidate:** exact finite-horizon metalevel Bellman planner with horizon 3 and stop action.
- **Comparators:** B1 one-step expected-value-of-computation policy; depth-2 expectimax (best expected terminal accuracy after at most two queries, with stop allowed).
- **Condition:** paired mean improvement of candidate over each comparator must be at least `delta_nec=0.02` normalized reward, and each paired 95% root-cluster bootstrap CI lower endpoint must exceed zero. Both comparisons required.
- **Roots:** 256 independent latent quality roots; all methods share root-level latent Z. No tuning on this evaluation set.
- **Inference:** paired root bootstrap, 10,000 resamples, two-sided 95% percentile interval; one-sided paired sign-flip test at 0.05 as supporting diagnostic.
- **No post-outcome margin changes.**

## G2 — exact estimator calibration

- **Exact targets:** `V_BA=0.7402`, `V_PI=1`, `V_B1=0.5`, `EVPI=0.2598`, `R_comp(B1)=0.2402`, `R_total(B1)=0.5`.
- **Estimator:** independent Monte Carlo episodes estimating all value components and their difference-based decomposition.
- **Design:** 100 independent replications, each with `M=2048` episodes.
- **Pass:** worst empirical RMSE across `V_BA`, `EVPI`, `R_comp`, and `R_total` has bootstrap upper 95% bound ≤ `0.025`; maximum absolute decomposition closure error ≤ `1e-12`.
- **Calibration is limited to this exact small instance and B1 reference policy.**

## G3 — shared allocator headroom

- **Estimand:** macro-normalized aggregate terminal accuracy over four heterogeneous projects at total query budget 10.
- **Oracle comparator:** privileged latent-Z allocator; diagnostic upper bound only.
- **Condition:** oracle minus equal split must have mean at least `delta_head=0.01`, and paired 95% root-bootstrap CI lower endpoint > 0.
- **Roots:** 512 independent multi-project roots.
- **No claim that oracle access is deployable.**

## G4 — comparator fidelity and tuning parity

- Included comparison set: B1 one-step metareasoning; exact depth-d expectimax for d∈{1,2,3}; fixed prior allocation; equal split; posterior-conditioned dynamic allocator; oracle diagnostic.
- The old restricted comparator decision (BMPS, dynamic VOC, canonical IDS, independent BAMCP excluded) remains explicit. These methods are not relabelled or approximated under their literature names.
- Tuning: 16 roots; held-out evaluation: 16 separate roots; same normalized terminal return; at most three candidate settings per tunable method; 120-second cap per method.
- **Pass:** every included method has a fidelity note, unit tests, and the declared common tuning/evaluation split; no held-out data used for tuning. No superiority condition is part of G4.

## G5 — power and end-to-end feasibility

Primary comparisons for the redesigned study:
- H2 stopping: adaptive stopping minus best fixed-budget net utility; non-inferiority margin `delta_NI=0.02`, and adaptive policy must use fewer expected queries.
- H3 compute allocation: dynamic allocator minus equal split at equal query budget; superiority margin `delta_alloc=0.01`.
- H4 wall-clock allocation: same outcome comparison under a common end-to-end wall-clock cap, with controller and environment stepping included; margin `delta_time=0.01`.

- Development roots: 256 independent roots per comparison, separate from G1/G3/G4 seed partitions.
- Multiplicity planning: one-sided Bonferroni alpha `0.05/3`; target power ≥0.80 for each primary comparison using paired-root variance.
- Projected confirmatory workload must fit a 600-second single-process budget with at least 10% reserve roots. This is the declared operational cap for this v4 package, not an assertion about the user's hardware.
- H4 common per-episode wall-clock cap: fixed at 10 ms after runtime microbenchmarking; both implementations must finish the same 10-query workload within the cap at p95, including controller and environment operations.
- No sample-size changes after freeze.

## G6 — preregistration and freeze integrity

- Pass only after G1–G5 pass, the full preregistration and analysis plan are hash-bound, a confirmatory manifest is generated from a fresh seed family disjoint from all historical and v4 development/retired roots, a one-shot seed ledger is enabled, and a development-only dry run passes without reading confirmatory outcomes.
- Freeze means design/seed/config integrity only; it does not mean the confirmatory study has been run or its hypotheses passed.
- AI-only technical review is disclosed; independent domain-expert review remains an author-owned pre-submission requirement, not fabricated as completed.

## Development seed partitions

Fresh roots will be generated only after this specification is frozen. Planned counts: G1 256 latent roots; G2 100 replication roots; G3 512 multi-project roots; G4 32 roots (16 tune/16 held-out); G5 H2 256 roots; G5 H3/H4 256 multi-project roots. Root IDs and integer seeds will be recorded. No confirmatory seeds are generated until G1–G5 have been assessed.
