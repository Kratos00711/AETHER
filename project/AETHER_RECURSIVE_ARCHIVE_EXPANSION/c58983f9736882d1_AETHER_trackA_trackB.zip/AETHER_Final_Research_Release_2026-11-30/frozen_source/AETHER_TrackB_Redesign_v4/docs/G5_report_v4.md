# G5 report v4 — power and end-to-end runtime feasibility

**Decision: PASSED (development feasibility for the v4 synthetic workload only).**

G5 was evaluated on the redesigned complementary-diagnostic testbed. The three primary comparisons were evaluated on 256 independent development roots per comparison. Power planning uses paired-root standard deviations (not standard errors), one-sided Bonferroni planning alpha `0.05/3`, and a target power of 0.80. H2/H3/H4 confirmatory planning also uses Holm step-down inference at familywise alpha 0.05.

## H2 — adaptive stopping versus best fixed budget

The compute price is 0.03 per query. Exact prior analysis establishes the best fixed budget as three queries (screen plus both diagnostics). Fixed-budget net utilities are:

| Fixed query budget | Exact expected net utility |
|---|---:|
| 0 | 0.5000 |
| 1 | 0.4700 |
| 2 | 0.4400 |
| 3 | **0.6502** |

The adaptive rule completes both diagnostics after a positive screen and stops after a negative screen. Its exact expected net utility is **0.6681**, an exact expected advantage of **0.0179** over the best fixed budget. Exact expected compute is 2.0 queries versus 3.0. In 256 paired development roots:

- Adaptive minus fixed-3 net utility: **+0.01607**.
- Paired 95% root-bootstrap CI: **[+0.00529, +0.02566]**.
- Observed mean adaptive query count: **1.96094** versus 3.0 fixed.
- Frozen non-inferiority margin: 0.02; lower confidence bound is above `-0.02`, and adaptive uses fewer queries.
- H2 passes.

The 5,000-episode H2 timing microbenchmark measured p95 **0.006670 ms** for adaptive stopping and **0.005509 ms** for fixed-3. The H2 comparison's primary estimand is net utility and query count, not a claim that adaptive execution is faster in wall-clock time.

## H3 — dynamic allocator at equal compute

- Independent paired four-project roots: 256.
- Both methods use exactly 10 query units per suite (four screens plus six diagnostic units).
- Dynamic minus equal-split normalized return: **+0.11130**.
- Paired 95% root-bootstrap CI: **[+0.10188, +0.12081]**.
- Frozen superiority margin: 0.01.
- H3 passes.

## H4 — dynamic allocator under a common wall-clock cap

The 5,000-episode timing benchmark includes project-root creation, the public-observation-only controller, allocation bookkeeping, every allocated diagnostic transition, and terminal scoring. Warm-up is excluded. Both methods execute the same 10-query suite. The frozen common p95 cap is 10 ms per suite.

| Controller | p50 | p95 | p99 | Mean |
|---|---:|---:|---:|---:|
| Dynamic | 0.032349 ms | **0.042033 ms** | 0.059459 ms | 0.033828 ms |
| Equal split | 0.029585 ms | **0.040511 ms** | 0.080662 ms | 0.031566 ms |

The timing loop runs both diagnostic channels for completed projects, executes the terminal parity action (randomized chance-level act when the chain is incomplete), and scores the realized episode. Project-specific random streams preserve paired latent/channel draws across the two controllers. Both p95 values are well below the 10 ms cap. The registered H4 paired effect uses the same analytically integrated expected-return estimand as H3; this timing run independently verifies that the complete environment/controller path, including terminal action and scoring, executes inside the shared cap. H4 passes under the declared cap.

## Multiplicity-aware power analysis

The paired-root standard deviation is used in the standard sample-size approximation. Planning alpha is one-sided `0.05/3 = 0.01667`; target power is 0.80. The confirmatory plan floors the root count at 64 and includes a 10% reserve.

| Comparison | Observed effect | Paired SD | Approx. N for 80% power | Planned primary N | Planned N incl. reserve | Approx. power at N=64 |
|---|---:|---:|---:|---:|---:|---:|
| G1 vs depth-2 | +0.23645 | 0.24044 | 11 | 64 | 71 | >0.9999 |
| H2 stopping | +0.01607 | 0.08386 | 48 | 64 | 71 | 0.9053 |
| H3 allocation | +0.11130 | 0.07761 | 6 | 64 | 71 | >0.999 |
| H4 wall-clock allocation | +0.11130 | 0.07761 | 6 | 64 | 71 | >0.999 |

G3 uses 64 primary roots plus 7 reserve roots. G2 uses 100 independent Monte Carlo replications plus 11 reserve replications, each with M=2048 episodes. G4 is a tuning/fidelity audit using 16 tuning and 16 separate held-out roots; it is not a confirmatory superiority hypothesis.

## Compute-budget projection

The declared single-process operational cap is 600 seconds. The measured-work projection for all planned roots plus reserves, multiplied by a 10× execution factor and with a minimum 60-second cold-start/I/O/analysis allowance, is **60 seconds** (estimated core measured work: **0.50398 seconds**). This is a conservative package-level planning assumption for the declared benchmark, not a guarantee about arbitrary hardware. The projected workload is within the 600-second cap.

## G5 decision and limitations

All three H2/H3/H4 criteria pass, each has at least 0.80 estimated planning power at the frozen root count, and the workload projection is within the declared compute cap. G5 therefore passes as development feasibility for the v4 synthetic benchmark and its 10-query/10-ms operating envelope. It does not establish production latency, GPU scaling, or external benchmark generalization. The confirmatory outcomes have not been run.
