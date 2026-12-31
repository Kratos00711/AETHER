# Source inspection / reading log

**Audit date:** 27 November 2026. **Reading standard used:** the accessible full paper's main narrative was examined across its problem/introduction, method or theory, evaluation/results (where present), and discussion/conclusion. This is not a statement that every appendix, supplementary file, reference, or copyrighted version history was read. For short papers, the full main text was inspected. The chart uses five distinct main-text-reviewed papers per claim. All six claims can therefore be compared against at least five papers rather than abstracts alone.

| Ref | Claim(s) | Main-text sections examined | Notes for TRIAGE |
|---|---|---|---|
| R02 Sezener & Dayan 2020 | C1, C3, C4, C6 | Abstract/introduction; static and dynamic value-of-computation definitions; asymptotic result; MCTS experiments/simple-regret evaluation; discussion | Direct MCTS VOC overlap. TRIAGE's distinction must be the explicit opponent-model EVPI vs finite-computation selection-regret measurement, not merely adaptive simulation. |
| R03 Lin et al. 2015 | C1, C3, C6 | Abstract/introduction; metareasoning planning formalization; value of additional thinking; approximate metareasoning algorithm; experiments; conclusion/future work | Establishes cost-sensitive thinking in online MDP planning. Not the same posterior-opponent decomposition. |
| R04 Frazier et al. 2008 | C2, C3 | Model/assumptions; knowledge-gradient definition; posterior mean/variance update; derivation and theorem; numerical examples; conclusion | KG baseline is grounded in sequential information collection under a specified statistical model. Transfer to correlated rollout estimates needs explicit derivation. |
| R13 Brennan et al. 2007 | C1, C2 | Abstract; partial-EVPI definition; nested Monte Carlo algorithm; max-of-estimates bias; shortcut conditions; correlated inputs/nonlinearity case studies; sample-allocation guidance | Directly warns that nested expectations and maximization create finite-sample bias; highly relevant to the proposed estimator. |
| R14 Oakley et al. 2010 | C1, C2 | Abstract; inner/outer simulation structure; sample-size recommendations; estimator error and covariance; case studies; confidence-interval discussion/conclusion | Relevant to Monte Carlo error and covariance across decision alternatives. TRIAGE should compare estimator bias and uncertainty, not only point error. |
| R15 Strong & Oakley 2013 | C1, C2 | Abstract; single-parameter partial-EVPI method; estimator construction; dependence/correlation conditions; bias and computational analysis; discussion/conclusion | Additional EVPI estimator precedent; supports comparing nested and alternative estimators against exact finite testbeds. |
| R06 Russo & Van Roy 2014 | C5 | Abstract; information-directed sampling criterion; expected regret / information ratio; policy construction; theoretical results; discussion | High conceptual overlap: actions are selected based on a regret-information trade-off. PROBE must beat this comparator to justify a separate claim. |
| R07 Guez et al. 2013 | C5 | Abstract; Bayes-adaptive formulation; posterior sampling; BAMCP tree-search algorithm; empirical comparisons; planning time; conclusion | Bayes-adaptive planning already reasons over uncertain models during Monte Carlo search. Compare against BAMCP, not just a non-Bayesian baseline. |
| R08 Yu et al. 2025 | C5 | Abstract/introduction; opponent-type representation; Bayesian posterior; Monte Carlo planning algorithm; focused exploration mechanism; benchmark experiments; conclusion | Very high domain overlap with Bayesian opponent modelling + planning + exploration. It makes a broad novelty claim for PROBE untenable. |
| R09 Kim & Kim 2017 | C5 | Full short-paper main text: action-table opponent model; MCTS integration; fighting-game evaluation; conclusion | Concrete prior example of opponent action modelling inside MCTS. |
| R10 Uriarte & Ontañón 2016 | C5 | Abstract/introduction; probabilistic replay-learned action model; informed playout policy; StarCraft evaluation; results and conclusion | Opponent-informed probabilistic models can guide MCTS and reduce uninformative playouts. |
| R17 Langlois et al. 2020 | C4, C6 | Abstract/introduction; multi-agent metareasoning structures and levels; taxonomy of problems/modes; resource-allocation discussion; synthesis | Broad multi-agent metareasoning prior art. Distinguish external resources assigned to agents from simulation calls assigned among independent planners. |
| R18 Carrillo et al. 2021 | C4 | Abstract/problem; communication-aware metareasoning architecture; decentralized task allocation method; scenarios and evaluation; conclusion | Multi-agent task-allocation metareasoning, not the same simulation-budget index or independent agent planning setting. |
| R20 Kowalski et al. 2026 | C4, C6 | Abstract/introduction; ensemble determinization MCTS setting; dynamic tree/simulation allocation; algorithm; benchmark design; results and discussion | Direct overlap in adaptive allocation of a fixed simulation resource inside one MCTS ensemble. Keep distinction at independent agents and posterior-model uncertainty explicit. Preprint status. |
| R21 Muppidi et al. 2026 | C3, C6 | Abstract/introduction; variable-delay real-time RL; state-dependent planning-budget gate; training and planner setup; multi-game results; discussion | Directly studies when/how long to think. Difference: learned state gate versus a model-uncertainty/compute-regret diagnostic. Preprint status. |
| R23 Barenboim & Indelman 2026 | C3 | Abstract/introduction; discrete-POMDP approximation bounds; anytime algorithm; deterministic guarantee derivation; experiments; conclusion | Provides a published anytime certification/stopping comparator; does not estimate opponent-model EVPI or CRR. |
| R24 Li 2019 | C4 | Full short conference-paper main text: MCTS root action objective; computing-budget allocation tree policy; lower bound on correct root selection; numerical experiment; conclusions | Direct intra-tree budget-allocation comparator; scope is nodes within one MCTS, not one shared scheduler across separate agents. |

## Five nearest main-text-reviewed papers per claim

- **C1:** R02, R03, R13, R14, R15.
- **C2:** R13, R14, R15, R04, R02.
- **C3:** R02, R03, R04, R21, R23.
- **C4:** R17, R18, R20, R24, R02.
- **C5:** R06, R07, R08, R09, R10.
- **C6:** R21, R20, R17, R02, R03.

## Limits and reading discipline

This is a focused prior-art review of the nearest identified works, not a systematic review of every paper in all databases. A main-text review means the paper's relevant conceptual, method, evaluation and discussion sections were examined; it does not imply that every appendix/supplement or all references cited within those papers were read. R01, R05, R11, R12, R16, R19 and R22 remain supplemental references and are not used to satisfy the five-paper-per-claim minimum. No source has been described as supporting an exact TRIAGE match unless that was verified in its text.
