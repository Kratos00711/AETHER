# Audit / Repair Addendum — v6.6

## V-IDS defect and repair
The variance-information numerator previously used the sum of both joint reward outcomes. That equals P(A*=j), so its ratio to pstar[j] was one and did not represent the conditional expected reward. Replaced with `joint[j, 1] / pstar[j]`. Added direct reconstruction tests from the same posterior draws, action-specificity/non-negativity, and near-certain-optimum behavior.

## KG reference validation
Added exhaustive enumeration of the two possible Bernoulli observations for each candidate arm and permutation invariance tests. This validates the one-step independent Beta-Bernoulli KG implementation only.

## Monte Carlo convergence
Added a reproducible IDS/V-IDS feature and achieved-objective convergence diagnostic with four posterior states and 5k–50k sample sizes against a 500k reference. The balanced symmetric case demonstrates why optimal mixture vectors can differ even when their achieved objectives are nearly equivalent.

## Test and integrity status
Full suite: 92 passed. Compilation passed. No historical source archive, frozen evidence, or confirmatory data were modified. The spreadsheet-runtime startup warning is environmental and non-fatal.

## Gate decision
G4 remains open. These repairs improve source-level correctness but do not establish complete canonical fidelity or policy-level superiority.
