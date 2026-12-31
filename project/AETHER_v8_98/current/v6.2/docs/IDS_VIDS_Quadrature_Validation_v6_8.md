# IDS / V-IDS posterior-statistics validation — v6.8

## Scope

This development audit validates the *inputs* to IDS and variance-IDS independently of the two-point mixture optimizer audited in v6.7. It does not close G4 or establish full canonical baseline fidelity.

## Independent reference

For independent continuous Beta posteriors, ties have probability zero. Let arm `j` be the maximizer. Its probability is evaluated as

\[
P(A^*=j)=\int_0^1 f_j(x)\prod_{\ell\ne j}F_\ell(x)\,dx.
\]

For action `a`, the joint success moment is

\[
E[\theta_a\,1\{A^*=j\}]=
\begin{cases}
\int_0^1 x f_j(x)\prod_{\ell\ne j}F_\ell(x)\,dx,&a=j,\\
\int_0^1 f_j(x)\,E[\theta_a1\{\theta_a\le x\}]\prod_{\ell\ne j,a}F_\ell(x)\,dx,&a\ne j.
\end{cases}
\]

The truncated first moment uses
\(E[\theta_a1\{\theta_a\le x\}]=\frac{\alpha_a}{\alpha_a+\beta_a}I_x(\alpha_a+1,\beta_a)\).

From these integrals the implementation reconstructs `pstar`, conditional Bernoulli success probabilities, mutual information \(I(A^*;Y_a)\), variance information \(\mathrm{Var}(E[Y_a\mid A^*])\), and expected regret \(E[\max_i\theta_i]-E[\theta_a]\). This reference is deterministic adaptive numerical quadrature, not symbolic exact arithmetic.

## Validation performed

- Added `src/aether_v6/ids_quadrature.py`, independent of the Monte Carlo code path.
- Added tests for symmetric Uniform Beta posteriors with 2–5 arms: `pstar=1/k`, `E[max(theta)]=k/(k+1)`, equal-arm symmetry, and the two-arm variance-information closed form `1/36`.
- Compared Monte Carlo `ids_statistics` with quadrature on skewed/diffuse, concentrated near-tie, dominant-arm, and highly skewed two-arm posteriors (300,000 draws per state); all errors stayed below 0.009 in the test.
- Separate 8-state, 500,000-draw diagnostic saved to `results/dev/ids_quadrature_validation_v6_8.json`.

Maximum absolute Monte Carlo-vs-quadrature discrepancies across that diagnostic:

| Quantity | Maximum absolute discrepancy |
|---|---:|
| Expected regret (`delta`) | 0.0004481 |
| Mutual information | 0.0007613 |
| Variance information | 0.0003472 |
| `pstar` | 0.0012913 |

These are observed discrepancies for the selected posterior grid and seeds, not uniform error guarantees or confidence bounds.

## Interpretation / limits

The observed agreement supports the numerical implementation over this finite diagnostic grid. It does not prove correctness for all Beta shape parameters, very large arm counts, extreme tail posteriors, or arbitrary reward models. The reference itself is subject to adaptive quadrature error. A broader stress suite (extreme shape parameters, scaling in arm count, independent quadrature settings, and sensitivity to MC sample size) remains warranted.

## Gate status

G4 remains OPEN. This audit is one component of canonical IDS/V-IDS validation only. Full policy-level replication, baseline tuning parity, shared information/computation budgets, and wall-clock/runtime comparisons remain outstanding. No confirmatory seeds are authorized by this development diagnostic.
