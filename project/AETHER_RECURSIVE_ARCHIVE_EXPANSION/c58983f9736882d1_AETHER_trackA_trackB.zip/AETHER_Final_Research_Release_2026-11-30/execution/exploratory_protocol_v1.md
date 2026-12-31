# AETHER Track B v4 — post-confirmatory exploratory robustness protocol v1

**Created:** 2026-11-30, after the frozen confirmatory execution completed.
**Classification:** exploratory only; not part of the frozen confirmatory hypothesis family and not eligible to retroactively change G1–G6 decisions.

## Purpose

Probe whether the registered synthetic findings depend on (a) the weak round-robin equal-split comparator, (b) the selected screen-signal blend, or (c) the H2 computation-price setting.

## Seed policy

Generate a fresh OS-random seed family after the confirmatory run. Screen it against historical Track B seed values, all v4 development seeds, all v4 confirmatory seeds, and all earlier exploratory seeds. Use 2,000 independent roots per scenario, with paired methods sharing each root. Do not consume confirmatory reserve roots.

## Analyses

1. **Allocator comparator strength:** compare frozen dynamic allocation against (i) frozen round-robin equal split, (ii) fixed prior allocation by known project stakes, and (iii) a signal-blind pair-aware balanced allocation that completes three projects and rotates the omitted project evenly. Use screen sensitivities 0.60, 0.75, 0.90, 0.95, 0.99; true diagnostic channels remain q_high=0.99, q_low=0.51. The registered dynamic policy remains fixed at its preregistered 0.95 posterior model and w=0.5; sensitivity variation therefore also probes misspecification.
2. **Signal-weight ablation:** at screen sensitivity 0.95, evaluate w in {0,0.25,0.5,0.75,1}. w=0 is the prior-only static allocation; w=0.5 is the frozen policy.
3. **H2 cost sensitivity:** evaluate per-query prices {0.01,0.03,0.06,0.10,0.15}. For each price, compare the screen-conditioned adaptive rule against the best fixed query budget in {0,1,2,3}; use the exact model posterior and query count, and report paired net-utility differences.

## Statistics and reporting

For each scenario, report paired mean differences and percentile 95% root-bootstrap intervals (10,000 resamples). The scenario seeds and code hashes are retained. These are descriptive robustness analyses; no confirmatory p-values, gate changes, or superiority claims are attached. The pair-aware and fixed-prior baselines are stronger comparator checks, not replacements for the frozen primary baseline.

## Interpretation constraints

All findings remain within the synthetic parity environment. Screen sensitivity changes are sensitivity analyses; allocator weight and compute-cost sweeps are ablations. No external-validity inference is permitted.
