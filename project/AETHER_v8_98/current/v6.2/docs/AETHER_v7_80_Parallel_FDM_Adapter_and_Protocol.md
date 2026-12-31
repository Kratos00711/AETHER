# AETHER v7.80 — Parallel FDM adapter and development protocol

**Date:** 5 December 2026  
**Parent:** v7.79  
**Active branch:** `current/v6.2`

## Parallel workstreams

### Workstream A — benchmark-source and protocol audit

The BBRL paper describes FDM priors/test distributions, an offline agent-training phase, sampling of test MDPs, one trajectory per sampled MDP in the example command, and separate offline versus online computation-time characterisation. Its online result files record trajectory-level computation timing because a single decision can be difficult to time precisely. The paper's inaccurate-prior condition is an all-ones uniform FDM. See the paper's benchmark and protocol sections and supporting information. This is a protocol reference, not source-code parity.

The public BBRL source checkout remains unavailable in this runtime. No C++ source has been copied and no author binary parity is claimed. The accessible author manuscript contains Algorithms 6–11 and Appendix B, so the distribution tensors and the BBRL BEB bonus rule were cross-checked directly against it. The standalone S2 supplement was not separately retrieved; Appendix B in the manuscript is the current source for the formal distributions.

The author manuscript makes the BBRL-specific BEB ambiguity concrete: Algorithm 11 adds `beta / c_<s,u,y>^(t)` to every transition reward. The pseudocode does not state how a zero transition count is regularized, nor whether FDM prior concentration is included in that count. The existing BEB-KN implementation therefore remains separate, and the BBRL-specific transition bonus remains blocked.

### Workstream B — structural-zero-aware FDM posterior

Added `bayes_rl_fdm_posterior_v780.py`. It supports nonnegative Dirichlet concentrations with positive row mass, preserves zero-concentration outcomes as structural zeros, samples only positive-support outcomes, updates observed transition counts, and rejects an observation that contradicts zero prior support. This adapter implements the duck-typed interface required by the independent Python BEB/SBOSS/BFS3 ports without changing their existing strictly-positive generic posterior.

### Workstream C — small-N development protocol runner

Added `bayes_rl_fdm_protocol_v780.py`. It separates:
- MDP-generation seed and trajectory seed;
- one-time prototype/agent initialization timing;
- per-MDP posterior-reset timing;
- per-decision online planning timing;
- discounted and undiscounted trajectory returns.

The runner supports the independent BEB-KN, SBOSS, and BFS3/FSSS ports. It is development-only and is not the BBRL C++ protocol. In particular, its offline timing is an initialization proxy rather than a measurement of author-code offline training. Results are not confirmatory and do not change gate status.

## Validation

- FDM posterior adapter tests: 5 tests.
- Protocol runner tests: 2 tests, including BEB, SBOSS, and BFS3 smoke paths.
- The previous v7.79 FDM tests and v7.74–v7.78 comparator tests are rerun alongside the new tests.

## Explicit non-claims

- No BBRL C++ source/binary parity.
- No exact reproduction of author-code offline training or trajectory timing.
- No N=500 reproduction or confirmatory run.
- No tuning, gate promotion, or paper drafting.

## Next checkpoint

1. Recover and inspect S1 algorithm pseudocode and S2 distribution supplement directly; transcribe exact source evidence.
2. Add the BBRL-specific transition-count BEB variant only after resolving zero-count and prior-pseudocount semantics from Algorithm 11 and source.
3. Compare the Python development harness against the author executable once the repository is accessible.
4. Build a protocol conformance checklist before any larger-scale evaluation.
