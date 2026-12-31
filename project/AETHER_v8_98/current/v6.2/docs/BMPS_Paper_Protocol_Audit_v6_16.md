# BMPS paper-protocol audit — v6.16

**Classification:** development protocol implementation and smoke test; not a paper-scale reproduction and not confirmatory.
**Gate:** G4 remains OPEN / NOT PASSED.

## Source-grounded multi-option protocol

Callaway et al. (UAI 2018), Section 4.2, describe the Bernoulli metalevel probability task with `k = 2..5`, total horizon `h = 25`, and computation costs from `10^-4` to `10^-1`. The paper reports BMPS training over 10 iterations of 1,000 episodes each, evaluating the five best weight vectors over 5,000 additional episodes and selecting the best, followed by 2,000 independent test episodes per cost/arm-count condition. The horizon is total metalevel actions and the final action must be STOP, so the computation cap is `h-1 = 24`.

Primary source: Callaway et al., *Learning to Select Computations*, UAI 2018, Section 4.2.1–4.2.2. https://cocosci.princeton.edu/papers/callawayLearningToSelect.pdf (also https://auai.org/uai2018/proceedings/papers/269.pdf).

## v6.16 changes

1. Added `src/aether_v6/bmps_protocol.py`, a staged protocol runner with separate train, shortlist-selection, and final-test episode partitions.
2. Defaults encode the paper-reported budgets: 10 policy proposals/iterations, 1,000 training episodes per iteration, top 5 candidates, 5,000 selection episodes per candidate, and 2,000 held-out test episodes.
3. The runner records total horizon and maximum computations, condition metadata, sample sizes, means/SD/SE, selected weights, and partition audit.
4. Added explicit `development_replication_not_confirmatory` classification. Smaller budgets are allowed for smoke tests but cannot be represented as paper-scale replication.
5. `run_bmps_multi_episode` now uses separate `SeedSequence` child streams for latent-world draws, object-level Bernoulli outcomes, and feature Monte Carlo. This removes accidental reuse of one PRNG stream across these stochastic roles.
6. Added validation for non-negative episode seeds, arm count, cost, and Monte Carlo sample count.

## Fidelity caveats — do not overclaim

- The paper-reported episode budgets and task grid are encoded, but this runner has not yet been executed at full scale.
- The BO proposal implementation is a transparent GP expected-improvement implementation, but we have not established exact equivalence to every optimizer setting in the authors' original code. Treat optimizer internals as an implementation choice pending source-code-level reproduction.
- The complete paper grid (`k=2..5` and all specified costs) has not been run.
- Exact-DP comparisons, blinkered policy comparisons, paired inference, and wall-clock/computation-overhead parity remain outstanding.
- The smoke test uses deliberately reduced budgets and is only an orchestration/partition test.
- No confirmatory seed manifest is created. The returned seeds are development-run seeds only.

## Validation

Targeted command:

```text
PYTHONPATH=src pytest -q tests/test_bmps.py tests/test_bmps_multi.py tests/test_bmps_horizon_v615.py tests/test_bmps_protocol_v616.py
19 passed in 0.94s
```

One scikit-learn GP kernel convergence warning occurred in the tiny orchestration test (noise-level optimum at configured lower bound). It does not fail the test; the BO kernel bounds should be sensitivity-checked before paper-scale runs.

A reduced actual smoke run (`k=2`, `h=5`, 2 BO iterations, 4 training episodes/iteration, top 1, 5 selection episodes, 7 test episodes, 64 feature-MC samples) completed. Train/selection/test seed sets were pairwise disjoint. This is not a performance result and is not comparable to the paper.

## Gate decision

G4 remains OPEN / NOT PASSED. The paper's sample-splitting protocol is now represented in code, but full-scale execution, optimizer fidelity, full-grid comparisons, and compute-budget parity remain unverified.
