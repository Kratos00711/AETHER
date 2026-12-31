# BMPS feature-level fidelity audit — v6.5

**Date:** 2026-12-01  
**Classification:** development-only source audit and numerical verification  
**Gate:** G4 remains OPEN / NOT PASSED

## Reference specification

The implementation was compared against Callaway et al., *Learning to Select Computations* (UAI 2018; arXiv:1711.06892). For the Bernoulli metalevel probability model, the paper specifies independent Beta beliefs, one computation per arm, posterior predictive Bernoulli outcomes, computation cost \(\lambda\), and a terminal reward equal to the maximum posterior mean. The multi-option BMPS feature policy is

\[
\widehat{VOC}(c,b;w)=w_1 VOI_1(c,b)+w_2 VPI(b)+w_3 VPI_{sub}(c,b)-w_4 cost(c),
\]

with \(w_1+w_2+w_3=1\), \(w_i\in[0,1]\), and \(w_4\in[1,h]\). The paper's multi-option evaluation uses \(k=2,\ldots,5\), horizon \(h=25\), a range of computation costs, Bayesian optimization, and independent policy evaluation.

## Audit findings

### Corrected / numerically supported

1. **VOI1:** one-step posterior predictive expectation of terminal maximum posterior mean minus current terminal value. The current implementation matches this definition for independent Beta-Bernoulli arms.
2. **VPI:** \(E[\max_i\theta_i]-\max_i E[\theta_i]\). A previous implementation used an expected positive part and was mathematically wrong. v6.4 corrected it.
3. **VPI-sub:** for computation \(c_i\), the expectation of the terminal value when parameter \(i\) is revealed perfectly while other parameters retain their current beliefs. For the one-parameter-per-arm relevance map, the implementation evaluates \(E[\max(\theta_i,\max_{j\ne i}\mu_j)]-\max_j\mu_j\).
4. **Exact DP reference:** backward induction uses the canonical terminal value \(\max_i\mu_i\), posterior-predictive Bernoulli transitions and computation cost at each nonterminal step.
5. **Terminal episode score:** the simulator returns the true selected arm parameter minus accumulated computation costs. Conditional on the posterior, its expectation is the terminal posterior mean minus costs, so its Monte Carlo expectation matches the paper's metalevel return. Individual episodes are noisier than direct expected terminal-value scoring.

### v6.5 numerical hardening

- Removed truncation of finite-sample Monte Carlo VPI estimates at zero. Population VPI is nonnegative, but a finite-sample estimate can be negative; clipping creates upward bias near zero.
- Added an explicit Monte Carlo diagnostic interface returning the raw VPI and VPI-sub estimates, standard errors, sample count and seed.
- Added numerical comparison against independent one-dimensional quadrature for non-symmetric Beta posterior vectors at \(k=2,3,4,5\).
- Added a regression test demonstrating that a valid small Monte Carlo sample can produce a negative VPI estimate and that the estimate is not silently replaced by zero.
- Added input validation for empty parameter vectors and invalid Monte Carlo sample counts.

## Remaining fidelity gaps — do not call this a full canonical replication

The code currently provides a research implementation of the multi-option feature policy, but the following paper-level requirements remain unverified:

- Full paper task grid and cost sweep have not been reproduced.
- Paper-scale Bayesian optimization training budget and independent validation-selection procedure are not yet reproduced end-to-end.
- The default development horizon and sample budgets in helper functions are smaller than the paper's \(h=25\) evaluation protocol.
- Feature-level numerical agreement does not establish policy-level performance parity.
- Exact DP becomes expensive at large \(k,h\); a tractable and independently validated reference strategy is needed for the full grid.
- Tuning and final test seeds must be disjoint, and every method must receive matched tuning/evaluation budgets.

## Gate decision

**G4 remains OPEN / NOT PASSED.** The feature equations are now supported by exact formula checks and independent numerical quadrature. This is not yet evidence that the full BMPS policy reproduces the published performance results or that AETHER beats BMPS.

## Reproduction

```bash
PYTHONPATH=src python -m pytest -q tests/test_bmps_mc_untruncated_v65.py
./run_tests.sh
```

## Primary reference

Callaway, F., Gul, S., Krueger, P., Griffiths, T. L., & Lieder, F. (2018).
*Learning to Select Computations*. Proceedings of UAI 2018.
https://arxiv.org/abs/1711.06892
