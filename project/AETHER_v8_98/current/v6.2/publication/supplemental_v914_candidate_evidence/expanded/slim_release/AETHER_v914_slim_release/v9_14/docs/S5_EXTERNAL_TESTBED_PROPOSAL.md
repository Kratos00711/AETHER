# S5: external or semi-external testbed: proposal (NOT executed; needs your approval)

**Candidate A (already scaffolded in the repo): the BBRL external-evidence track.** The workspace contains BBRL source-acquisition, admission, build-audit, protocol-manifest and analysis scripts (`tools/*bbrl*`), reference agents (BEB, SBOSS, BFS3, BAMCP double-loop), and a state note that says the BBRL BEB/BFS3 confirmatory matrix remains unexecuted.
**Not determined in v9.14 (must be checked before committing):** compute and resource budget (run `tools/assess_bbrl_resource_budget_v806.py` and read its output), native-build admission status, the benchmark source licence, and whether the AETHER decomposition maps meaningfully onto BBRL tasks.

**Candidate B (named only, not evaluated):** established game or planning benchmarks such as microRTS or FightingICE, where exact evaluation is not trivial.

**Preregistration skeleton (fill in before any run):**
- Question: does decomposition-guided stopping or allocation beat the named baselines at equal compute on [benchmark]?
- Hypotheses and expected signs: [to be written by you]
- Baselines: BAMCP, BEB, SBOSS, BFS3 (existing reference agents), plus fixed-budget and pair-aware/equal-share controls
- Primary metric and margin: [to be set before seeing data]
- Seeds: a new family with a whole-number disjointness scan against all historical numbers (method in `results/seed_disjointness_v914.txt`)
- Necessity gate: show exact evaluation or greedy cannot solve the task cheaply before comparing allocators
- Reporting: everything reported, deviations logged, anything unplanned labelled exploratory
