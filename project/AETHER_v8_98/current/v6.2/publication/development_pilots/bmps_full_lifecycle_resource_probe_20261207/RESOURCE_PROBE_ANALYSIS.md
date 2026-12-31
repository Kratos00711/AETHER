# BMPS full-lifecycle resource probe (development only)

**Classification:** synthetic resource measurement only. No confirmatory experiment, manifest, or reward outcome was retained. This is not canonical resource parity.

- Completed: 8/8 isolated jobs; four corner cells (k=2/5 × cost=0.0001/0.1), two repetitions each.
- Reduced per-job budgets: 3 BO proposals × 20 training episodes, 2 shortlist candidates × 20 episodes each, and 20 test episodes; horizon 8, MC 128. Total 120 episodes/job.
- Exact overlap with the current archive explicit-literal inventory: 0 for the two fixed development root integers. This is not derived-stream disjointness proof (P7 remains open).
- The initial failed attempt is preserved in `FAILED_ATTEMPT_01.json`: root 9,640,000,101 produced a legacy GP random state outside sklearn’s uint32 range. The successful probe changed only to in-range fixed synthetic integers; it did not change the method or design.
- Four GP fits emitted a convergence warning because the length-scale reached its lower bound. All 8 jobs completed; report this as a small-development-run limitation.

## Resource summaries

| Phase / measure | Median | Range |
|---|---:|---:|
| BO training phase (s) | 0.0375 s | 0.0150–0.0868 s |
| Shortlist validation phase (s) | 0.0268 s | 0.0080–0.0597 s |
| Held-out test phase (s) | 0.0139 s | 0.0040–0.0274 s |
| BO proposal/orchestration phase (s) | 0.0250 s | 0.0212–0.0316 s |
| Spawn-isolated end-to-end wall (s) | 2.0422 s | 1.9888–2.1511 s |
| CPU (s) | 1.9219 s | 1.9062–2.0469 s |
| Peak RSS (MiB) | 150.9121 MiB | 150.6328–151.1602 MiB |

These small-budget timings show where the full BMPS pipeline spends time, but do not support scaling estimates to the canonical 10×1,000 training, 5×5,000 shortlist, and 2,000 test budgets. The pilot covers only selected corner cells, a single Windows/Python platform, two repetitions, and one AETHER BMPS configuration. Depth-2 has no corresponding BO/shortlist lifecycle; its online-only resource profile remains separate. No approved caps, equal-resource quality curve, or canonical matched resource panel exists. **P8 remains open.**
