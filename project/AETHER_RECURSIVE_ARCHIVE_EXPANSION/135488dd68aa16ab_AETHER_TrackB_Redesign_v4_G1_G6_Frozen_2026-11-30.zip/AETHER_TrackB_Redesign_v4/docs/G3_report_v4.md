# G3 report v4 — oracle allocation headroom

**Decision: PASSED (development oracle-headroom criterion).**

The six remaining diagnostic query units were allocated across four projects after one screen per project, under a total 10-query budget. Equal split completes projects 0 and 1; the oracle observes latent quality and completes the three highest-value projects. The oracle is strictly a privileged diagnostic upper bound.

- Independent development roots: 512.
- Mean macro-normalized oracle improvement over equal split: **+0.11008**.
- Paired 95% root-bootstrap CI: **[0.10305, 0.11704]**.
- Frozen margin: **0.01**.
- Both point-margin and positive-lower-bound conditions passed.

This result shows headroom in the redesigned synthetic workload. It is not evidence that a deployable system can observe latent quality; the deployable v4 allocator uses only public screening observations and known stakes.
