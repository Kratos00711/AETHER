# AETHER v8.86 — BBRL paper-grounded protocol and baseline inventory

**Date:** 2026-12-05  
**Active development line:** `current/v6.2`  
**Parent:** v8.85  
**Evidence class:** public article HTML inspected; no BBRL source archive or S1/S2/S3 PDF bytes retrieved.

## 1. Why this batch matters

The prior checkpoint concentrated on release/source acquisition and a prospective SBOSS parser check. This batch adds a deeper paper-grounded reconstruction from the full PLOS article HTML. It records the historical benchmark's actual evaluation workflow, the algorithms and parameter grids visible in the article, the three benchmark families, and what can—and cannot—be carried into AETHER baseline design.

The article is *Benchmarking for Bayesian Reinforcement Learning*, Castronovo et al., PLOS ONE 11(6), e0157088, published 2016-06-15, DOI `10.1371/journal.pone.0157088`.

Primary public source:
- Article HTML: https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0157088
- Supporting Information links listed by the article: S1 algorithm pseudocode, S2 MDP distributions in detail, S3 paired sampled Z-test.

The article's abstract describes a benchmark over distributions of MDPs and a computation-time analysis to compare non-anytime algorithms. The article says the library contains three test problems, each with two prior distributions, and seven state-of-the-art RL algorithms. Its experiment discussion additionally includes a Random baseline; this inventory therefore contains eight entries: seven non-random methods plus Random.

## 2. Historical BBRL protocol — article-literal reconstruction

### 2.1 Experiment definition

An experiment is defined by a prior distribution and a test distribution. The benchmark uses Flat Dirichlet Multinomial (FDM) distributions. The transition matrix is the varying/unknown component for MDPs drawn from a distribution; the reward function is fixed within the distribution specification.

The paper distinguishes:
- **Accurate case:** the test distribution is fully known and matches the prior.
- **Inaccurate case:** the test distribution differs from the prior; the paper represents lack of transition knowledge with a uniform FDM prior whose concentration vector is all ones (each transition has been observed once).

### 2.2 Evaluation sequence

The article's five-step BBRL workflow is:
1. Create prior and test distribution files.
2. Create an experiment containing `N` MDPs, with `n_simulations_per_mdp = 1`, discount factor `γ`, and horizon limit `T`.
3. Create an agent from an algorithm, its parameter set, and a prior distribution; the agent file stores offline training time.
4. Run the experiment with the experiment file, algorithm and agent file. The result file stores transitions and computation time.
5. Export results into performance/time graphs and tables.

For each sampled MDP, one trajectory is sampled to estimate the agent's return. The trajectory is truncated at horizon `T`; the paper sets the approximation-error tolerance to `0.01`.

### 2.3 Timing semantics

The paper explicitly distinguishes:
- offline computation: prior-based preparation before interacting with the MDP;
- online computation: time consumed for decisions during interaction.

It compares offline time alone, empirical average online time, and joint offline/online bounds. However, it notes that precise timing of a single decision is often impossible in the implementation and reports computation time per trajectory. The BBRL implementation does not pass a computation budget to agents: agents run as long as needed and time is analyzed afterward. The paper explains this choice partly by the diversity of algorithms and the lack of native anytime behavior.

This is a key protocol boundary. Historical BBRL is not an explicit per-agent computation-budget benchmark. It is a posteriori time-characterized comparison.

### 2.4 Selection procedure under time bounds

For each experiment and pair of offline/online constraints, the article describes:
1. discard agents that violate the constraints;
2. for each algorithm, select the agent with the best average performance;
3. build a set of agents whose performances are not significantly different, using a paired sampled Z-test at 95% confidence (details assigned to S3).

The paper says it evaluates all possible combinations of the listed reasonable parameter values, including algorithms without an explicit offline phase, rather than choosing an arbitrary optimization algorithm for parameter tuning.

## 3. Article-visible algorithm and parameter inventory

These are article-rendered tested values, not verified native defaults and not AETHER-tuned settings.

| Method | Paper description | Tested parameter values |
|---|---|---|
| Random | Uniformly random action | None |
| ε-Greedy | Approximate current MDP and Q-function; random action with probability ε, otherwise greedy | ε = 0.0, 0.1, …, 1.0 |
| Soft-max | Action probability proportional to Q; temperature controls greediness/randomness | τ = 0.05, 0.10, 0.20, 0.33, 0.50, 1, 2, 3, 5, 25 |
| OPPS-DS | UCB1 over a discrete E/E strategy space; each arm evaluation is one trajectory on a sampled MDP | β = 50, 500, 1,250, 2,500, 5,000, 10,000, 100,000, 1,000,000; formula-complexity value is image-rendered and not text-recoverable |
| BAMCP | UCT-style planning in a belief-augmented MDP with sparse sampling | K = 1, 500, 1,250, 2,500, 5,000, 10,000, 25,000; depth = 15, 25, 50 |
| BFS3 | FSSS-style forward search in belief-augmented MDP; sampled model and lower/upper bounds for pruning | K = 1, 500, 1,250, 2,500, 5,000, 10,000; C = 2, 5, 10, 15; depth = 15, 25, 50 |
| SBOSS | Dirichlet-based uncertainty bounds; adaptive model sampling and posterior resampling; merged MDP | ε = 1, 10⁻¹, 10⁻², 10⁻³, 10⁻⁴, 10⁻⁵, 10⁻⁶; δ source rendering retained as ambiguous (see below) |
| BEB | Mean posterior MDP with exploration bonus based on transition visit counts | β = 0.25, 0.5, 1, 1.5, 2, 2.5, 3, 4, 8, 16 |

### SBOSS δ rendering ambiguity

The article HTML extraction renders the tested δ list as:

`9, 7, 5, 3, 1, 1e-1, 1e-2, 1e-3 n 1e-4, 1e-5, 1e-6`

The `n` between `1e-3` and `1e-4` is retained as an extraction ambiguity. The full normalized δ grid is therefore deliberately left unset in the machine-readable inventory pending inspection of the original PDF/table or source configuration. It is not silently rewritten as a comma.

## 4. Historical benchmark families

The paper describes three FDM benchmark distributions:

| Benchmark | State/action dimensions | Article description |
|---|---:|---|
| Generalised Chain (GC) | 5 states, 3 actions | Start at state 1; traverse states 2–4 to reach high-reward state 5; actions can advance or reset to state 1 |
| Generalised Double-Loop (GDL) | 9 states, 2 actions | Two five-state loops meet at state 1; one is a low-reward trap and the other yields higher reward; transitions can reset to state 1 |
| Grid | 25 states, 4 actions | 5×5 grid from one corner to the opposite goal; directional actions can fail; reaching the goal returns to start with reward |

The article points to S2 for the detailed distribution definitions. Since the S2 PDF bytes were not retrieved, this checkpoint does not claim to reconstruct the complete FDM concentration vectors or reward arrays. The dimensions and qualitative topology above are the article HTML description only.

## 5. What the paper reports about comparative outcomes

The paper's discussion is scenario-dependent; it explicitly concludes that no single algorithm dominates across all scenarios.

### Accurate prior case (paper's reported interpretation)
- OPPS-DS and BEB are reported among the best at the least restrictive combined time bounds.
- SBOSS can appear early under tight online-time bounds, followed by ε-Greedy and BEB as online allowance increases.
- BFS3 becomes competitive in the Generalised Chain setting at higher online allowance; BAMCP does so in Generalised Double-Loop.
- Neither BFS3 nor BAMCP competes with BEB/ε-Greedy in the Grid setting in the paper's described comparison.
- Soft-max is reported as never reaching the top in this case.

### Inaccurate prior case (paper's reported interpretation)
- OPPS-DS is reported as a strong overall choice, best in two of three experiments and among the best in the remaining one.
- SBOSS improves substantially relative to its accurate-case results and is a good alternative to BAMCP/BFS3 in the first two experiments.
- BEB is less competitive than in the accurate case and is beaten by BAMCP/BFS3 in the Grid experiment.
- ε-Greedy remains a decent choice except in the first experiment; Soft-max remains poor in the reported results.

These are summaries of the article's narrative, not independently reproduced measurements. They are not evidence that the same ranking should hold in AETHER's environment.

## 6. AETHER implications — explicitly model-derived recommendations

The following are engineering recommendations inferred from the paper, not statements made by the paper about AETHER:

1. **Separate reproduction from prospective comparison.** A BBRL-style reproduction should preserve one trajectory per sampled MDP, the original prior/test distributions, and the paper's offline/online post-hoc timing. AETHER's prospective experiment should separately enforce preregistered matched information, computation, and wall-clock budgets.
2. **Do not equate native parameter values across algorithms.** `K`, `C`, `depth`, `β`, `ε`, `δ`, and `τ` control different algorithmic operations. Matching their numeric values is not a resource match.
3. **Retain per-method parameter semantics and grids.** For historical reproduction, preserve the paper's listed grid and all tested combinations where recoverable. For prospective AETHER, use preregistered tuning/evaluation separation and report the full resource/performance frontier rather than cherry-picking a single setting.
4. **Report time granularity honestly.** The historical paper's implementation reports per-trajectory computation time when per-decision timing is too imprecise. AETHER's phase-aware timing design should not claim historical measurement equivalence; record its own phase-level wall-clock, CPU/RSS/GPU provenance and validation/test separation.
5. **Do not claim baseline parity from a paper description.** The paper's prose gives high-level algorithm descriptions and parameter grids. S1 contains pseudocode; source implementation and exact code paths require actual supplement/source artifacts.
6. **Treat BBRL's own implementation caveat seriously.** The paper explicitly says its benchmark compares implementations of algorithms, not abstract algorithms in isolation. AETHER should report implementation identity, version, dependencies, and deviations for each baseline.

## 7. Retrieval and evidence limits in v8.86

A fresh runtime retrieval attempt still failed before HTTP because DNS resolution for `api.github.com`, `github.com`, and `journals.plos.org` was unavailable. The web-accessible article HTML was nevertheless opened and inspected. The S1/S2/S3 DOI links are visible on the article page, but opening those individual DOI/PDF resources failed in the web retrieval channel.

| Item | v8.86 status |
|---|---|
| Full PLOS article HTML | Inspected |
| Article-visible algorithm descriptions and parameter grids | Recorded |
| Article-visible benchmark dimensions/topologies | Recorded |
| S1 pseudocode PDF bytes | Not retrieved |
| S2 MDP detail PDF bytes | Not retrieved |
| S3 paired Z-test PDF bytes | Not retrieved |
| BBRL 2.0 source archive/full commit SHA | Not retrieved |
| SBOSS C++ parser | Not inspected |
| CMake/license bytes | Not inspected |
| Native build/parser tests | Not run |
| Algorithm parity | Not established |
| Confirmatory N=500 experiments | Not authorized/not run |

## 8. Validation

The new module `bayes_rl_bbrl_paper_protocol_evidence_v886.py` stores the article-grounded inventory and validates that:
- all eight paper entries (Random plus seven non-random methods) remain present;
- benchmark dimensions and historical protocol fields are not silently changed;
- the SBOSS δ extraction ambiguity remains explicit;
- supplement/source/native claims remain false until actual artifacts are retrieved;
- AETHER recommendations remain labeled as model-derived interpretation;
- no research gate or confirmatory authorization is changed.

Focused tests are recorded in `diagnostics/BBRL_PAPER_PROTOCOL_VALIDATION_v886.json`. The full repository test suite is not claimed as run.

## 9. Gate and authorization state

No research gate changes in v8.86. G0 remains open; G1 is not passed; G2/G3/G4/G5 remain open or incomplete; G6 is not frozen. No confirmatory experiment, tuning campaign, or paper drafting is initiated.

## 10. Next consolidated work package

1. Obtain S1/S2/S3 PDFs through an accessible source and hash the original bytes.
2. Verify SBOSS δ values against the original supplement/configuration, not OCR text.
3. Obtain BBRL 2.0 source pinned to a full commit SHA; inspect SBOSS parser, CMake, and license.
4. Build the upstream implementation in isolation only after source admission.
5. Execute distinct-value parser sentinel tests, then a separately designed source-to-Python differential conformance suite.
6. Keep historical BBRL reproduction and prospective AETHER matched-budget experiments as separate protocols.
