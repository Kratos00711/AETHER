# AETHER v6.24 — current continuation state

Active working package: `current/v6.2/`.

Added `src/aether_v6/bandit_tree.py`: a stochastic complete binary bandit-tree environment based on Sezener & Dayan (UAI 2020) Section 6.1 and Appendix D. It implements the paper-reported depth-7/128-arm structure, requested-subtree transition probability 0.75, correlated Gaussian arm means with mean 0.5 and Normal observation noise SD 0.1, and uncorrelated Uniform(0.45,0.55) arm means with Normal observation noise SD 0.01. It provides rollout sampling and exact bottom-up ground-truth root Q-values/objective simple regret.

Kernel caveat: the paper says RBF scale parameter 1 but does not specify its input coordinate convention in Appendix D. Current reproducible operationalization uses binary path vectors and unit-amplitude `exp(-||x-y||^2/(2 ell^2))`, ell=1. Do not claim exact author-code covariance equivalence until verified.

Validation: 13/13 bandit-tree tests passed; combined bandit-tree + PST + Gaussian posterior + Gaussian metareasoning + UCT regression group 36/36 passed in 13.80s; compileall passed. Full integrated suite was attempted but exceeded the 300-second execution limit (partial progress only); NOT VERIFIED in this increment. No performance experiment or confirmatory run performed.

Next: implement and independently validate the stochastic-transition PST recursion / VOC(phi_n) one-computation values, then connect the leaf computation to UCT rollout-return sampling. The paper's VOC(psi_n) bandit-tree experiment was not implemented by the authors due to computational expense; do not force it into this benchmark. Paper hyperparameter tuning and matched baseline replication remain outstanding.

Gate status unchanged: G0 open; G1 not passed; G2/G3/G4/G5 open; G6 not frozen. No confirmatory seeds generated. Historical evidence remains immutable.
