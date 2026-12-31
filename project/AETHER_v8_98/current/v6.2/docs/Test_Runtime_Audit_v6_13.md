# Test runtime audit — v6.13

## Motivation

v6.12 full-suite execution exceeded the available time limit. Verbose pytest output localized one substantial cost to the dense pairwise optimizer reference and later reached the VOC tests.

## Optimizer reference

The original test evaluated each q point in Python and allocated a new probability vector for every grid point. The v6.13 version computes the same affine regret/information values over the unchanged `np.linspace(0,1,2001)` grid using NumPy arrays. The independent dense-grid criterion is preserved.

Targeted command:

```bash
PYTHONPATH=src pytest -q tests/test_ids_optimizer_v67.py --durations=5
```

Observed: 13 passed in 0.06s.

## VOC pilot test

The paired pilot unit test is intended to verify data-flow invariants (same latent world for methods, valid regret, expected row count), not compare estimator accuracy. It now uses two roots, one decision step and 32 outer samples. Dynamic VOC reproducibility and three-root-group behavior remain covered by separate tests.

Targeted command:

```bash
PYTHONPATH=src pytest -q tests/test_voc.py --durations=10
```

Observed: 6 passed in 0.35s.

## Aggregate suite

The complete suite was attempted more than once with a 300-second ceiling and did not finish. Verbose progress reached the VOC test section, but the run timed out. This is recorded as NOT VERIFIED; no pass count is inferred. Further profiling must isolate aggregate interaction/resource behavior before reporting a full-suite result.

## Scope boundary

No production algorithm, experiment result, seed, or scientific gate was changed. The reduced VOC pilot is a smoke test only; it must not be used as evidence of Dynamic VOC estimator accuracy or policy performance.
