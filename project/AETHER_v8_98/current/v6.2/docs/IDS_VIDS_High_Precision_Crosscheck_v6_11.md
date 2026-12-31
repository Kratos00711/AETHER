# IDS/V-IDS high-precision cross-check — v6.11

## Purpose

v6.10 introduced SciPy QUADPACK integration on the logit line and rejected cases where QUADPACK could not certify its requested tolerance. This increment adds a genuinely separate numerical implementation to cross-check the reference where both methods are supported.

## Independent formulation

For independent Beta posteriors, the probability that arm i is optimal is

\[
p_i=\int_0^1 f_i(x)\prod_{j\ne i}F_j(x)\,dx.
\]

The joint moment for action a and optimal arm i is

\[
J_{ia}=\mathbb E[\theta_a\mathbf 1\{A^*=i\}].
\]

For a=i, its integrand is \(x f_i(x)\prod_{j\ne i}F_j(x)\). For a not equal to i, it is \(f_i(x)\,\mathbb E[\theta_a\mathbf 1\{\theta_a\le x\}]\prod_{j\ne i,a}F_j(x)\). The implementation evaluates these integrals directly in x using mpmath arbitrary precision and tanh-sinh quadrature. The v6.10 implementation instead uses SciPy adaptive quadrature on the logit-transformed line.

From p and J, the implementation reconstructs expected regret, mutual information and variance information. It does not call the Monte Carlo baseline implementation.

## Supported domain and limitations

Current explicit supported domain: 2–5 arms, finite Beta shape parameters each >= 0.5, precision 25–100 decimal digits. Inputs outside the domain are rejected. This conservative restriction avoids claiming arbitrary-precision reliability for the most singular endpoint cases before they have been independently certified.

## Results

Four cases were checked at 40 decimal digits: Uniform two-arm, asymmetric three-arm, half-shape two-arm, and asymmetric four-arm. Maximum absolute discrepancy between mpmath and SciPy outputs was 1.67e-16 for expected regret, 5.78e-13 for mutual information, 2.75e-13 for variance information, and 2.22e-16 for pstar. See `results/dev/ids_high_precision_crosscheck_v6_11.json`.

Full test suite: 118 passed; compilation passed.

## Interpretation

Agreement is strong over this finite test set and supported domain. The result is not a universal error guarantee. The v6.10 endpoint limitation for highly singular sub-0.5 shape configurations is not resolved by this increment. The high-precision implementation is a cross-check, not a replacement for the SciPy reference.

G4 remains open. Full canonical IDS/V-IDS reproduction, policy-level comparisons, tuning parity and runtime parity remain required.
