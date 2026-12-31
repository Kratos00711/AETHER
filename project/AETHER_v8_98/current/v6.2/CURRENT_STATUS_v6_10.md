# AETHER v6.10 — IDS/V-IDS endpoint-robust quadrature audit

Date: 2026-12-01
Active development line: v6 (package directory remains `current/v6.2/` for path continuity).

## Change

Replaced the previous finite-interval Beta-density quadrature in `src/aether_v6/ids_quadrature.py` with adaptive integration on the logit line. Under x = logistic(t), the Beta density times the Jacobian is evaluated in log space using `logaddexp`, avoiding direct endpoint evaluation at x=0 or x=1. Integration warnings and error estimates that fail certification are hard errors; no finite-but-unverified result is accepted.

## Validation

- Full test suite: 112 passed.
- `compileall`: passed.
- Existing closed-form Uniform Beta checks (2–5 arms), MC cross-check cases and 8-arm test pass.
- Added/retained strict rejection of a very singular two-arm case where QUADPACK reports roundoff and cannot certify the requested tolerance.
- Additional manual stress cases: two-arm Beta shapes as small as 0.05 were accepted; a three-arm highly singular case and an even more extreme 0.01-shape case were rejected. This is deliberate fail-closed behavior, not evidence that all alpha,beta<1 cases are supported.

## Interpretation / limitations

The logit transformation removes the direct endpoint singularity and improves several difficult cases, but adaptive QUADPACK can still fail its error certification for extremely small shape parameters or multi-arm singular configurations. Such cases remain unsupported by this reference and must not be included as validated. The returned quadrature error estimate is numerical evidence, not a formal proof of global error.

No IDS/V-IDS algorithmic performance claim follows from this numerical-reference work. G4 remains open pending full canonical baseline fidelity, tuning parity and matched-computation evaluation. G0–G6 status otherwise remains unchanged. No confirmatory seeds were generated.

## Reproduction

From this directory:

```bash
PYTHONPATH=src pytest -q
python -m compileall -q src tests
```

## Next

Compare the logit-integral reference against an independently implemented arbitrary-precision method (e.g. mpmath with interval splitting / tanh-sinh) on accepted and rejected cases. Establish a documented supported parameter envelope before broadening the benchmark grid.
