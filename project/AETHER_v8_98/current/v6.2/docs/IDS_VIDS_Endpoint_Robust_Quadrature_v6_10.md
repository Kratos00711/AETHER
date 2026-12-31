# IDS/V-IDS endpoint-robust quadrature — v6.10

## Motivation

The v6.9 audit identified that direct integration over x in [0,1] can be numerically difficult when Beta shape parameters are below one. Finite return values accompanied by `IntegrationWarning` were not accepted as valid references.

## Method

For X ~ Beta(a,b), substitute x = logistic(t), t in (-infinity,infinity). The transformed density is

`exp(a * log(x) + b * log(1-x) - betaln(a,b))`,

where the two log terms are evaluated stably as `-logaddexp(0,-t)` and `-logaddexp(0,t)`. This avoids evaluating `log(0)` after floating-point logistic saturation. The probability-of-optimality and joint conditional-reward integrals are evaluated separately with adaptive QUADPACK integration. Integration warnings and excessive reported error estimates cause explicit failure.

## Results

The full suite passes (112 tests). Existing Uniform closed-form checks and Monte Carlo cross-checks remain passing, including the eight-arm test. Manual stress checks accepted several two-arm cases with shape parameters 0.05–0.22, while a three-arm case with multiple very small shapes and a two-arm case with shapes 0.01–0.04 were rejected due to QUADPACK roundoff/error-certification warnings.

## Conclusion

The logit transformation improves endpoint handling but does not solve every highly singular multi-arm case. Fail-closed behavior is retained. The supported parameter envelope is not yet established. An arbitrary-precision independent cross-check is the next requirement.

This audit validates numerical-reference behavior only; it does not close G4 or demonstrate IDS/V-IDS superiority.
