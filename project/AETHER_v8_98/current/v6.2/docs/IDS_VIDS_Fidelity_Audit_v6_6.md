# IDS / V-IDS Fidelity Repair and Numerical Audit — v6.6

Date: 2026-12-01  
Classification: development-only; not preregistered or confirmatory.

## 1. Defect found

The variance-based information proxy in `bandit_baselines.py::ids_statistics`
was implemented with

`joint.sum(axis=1) / pstar`

as the conditional reward mean. Since `joint` contains both reward outcomes,
this ratio is identically one for every optimal-arm class with nonzero mass.
Consequently the calculated variance-information vector was wrong and
largely action-independent. V-IDS could therefore select a distribution
based on a corrupted denominator.

## 2. Repair

For each candidate action `a`, the implementation now computes

\[
v_t(a)=\operatorname{Var}_t(\mathbb E_t[Y_a\mid A^*])
=\sum_j P_t(A^*=j)
\left(\mathbb E_t[Y_a\mid A^*=j]-\mathbb E_t[Y_a]\right)^2.
\]

In the Beta-Bernoulli setting, the conditional mean is obtained from the
joint event probability as

`joint[j, 1] / P(A*=j)`.

The mutual-information IDS estimator is unchanged. The two-point-support
optimization is retained: Russo and Van Roy show an optimal distribution
can be chosen with at most two actions for the information-ratio objective.
The variance-based ratio is a distinct approximation and should not be
described as minimizing the mutual-information ratio.

## 3. Tests

Added `test_vids_variance_information_v66.py`:
- exact equality to a separately reconstructed conditional-mean variance
  using the same posterior draws;
- action-specificity and non-negativity;
- near-zero variance when the optimal-arm identity is effectively certain.

Added `test_kg_exact_reference_v66.py`:
- KG agrees with exhaustive enumeration of the Bernoulli predictive outcomes
  `{0,1}` for each action;
- KG is invariant under arm permutation.

## 4. Monte Carlo convergence diagnostic

Reproducible script:
`experiments/ids_vids_mc_convergence.py`

Stored output:
`results/dev/ids_vids_mc_convergence_v6_6.json`

Design:
- four fixed Beta-Bernoulli posterior states (2, 3 and 4 arms);
- independent 500,000-draw reference estimates;
- five independent lower-sample runs at 5,000, 10,000, 25,000 and 50,000 draws;
- compares posterior optimal-arm probabilities, expected-regret gaps,
  mutual information, variance information, and achieved reference
  information-ratio objective.

Interpretation:
- Feature RMSE generally decreases with sample size, though it is not
  strictly monotonic in every finite set of five seeds.
- On symmetric posteriors, optimal action mixtures can be non-unique.
  Therefore L1 distance between two optimal mixtures is not a valid
  convergence metric by itself. The audit instead compares their achieved
  objective under the high-sample reference features.
- On the balanced two-arm case, mean relative excess reference objective
  is about 1.0% (IDS) and 0.75% (V-IDS) at 5,000 samples, decreasing at
  larger sample counts.
- The imbalanced and close-arm cases yielded the same optimal objective
  across the tested sample counts in this small diagnostic.
- These four synthetic states do not establish universal convergence,
  regret performance, or baseline superiority.

## 5. Scope and remaining fidelity work

This implementation is for independent Beta-Bernoulli arms with Bernoulli
observations and a posterior-sampling approximation to the optimal-arm
identity. It is not a general IDS implementation for arbitrary reward
likelihoods, contextual bandits, or structured action spaces.

Still required for G4:
- compare each IDS and V-IDS quantity against independently implemented
  numerical references across a broader posterior grid;
- assess posterior-sample counts and tie-handling sensitivity;
- audit RNG coupling and per-round compute cost;
- test policy-level regret under matched information and wall-clock budgets;
- validate the exact variant and all parameter conventions used in the
  selected published baseline.

## 6. Gate decision

**G4 remains OPEN.** The concrete V-IDS conditional-mean bug is repaired and
covered by regression tests. KG's one-step Beta-Bernoulli formula passes
exhaustive outcome enumeration. This is source-level and numerical
development evidence only; no confirmatory claims are made.
