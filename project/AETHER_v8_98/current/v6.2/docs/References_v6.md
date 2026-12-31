# References for AETHER v6 baseline implementations

1. Callaway, F., Gul, S., Krueger, P. M., Griffiths, T. L., & Lieder, F. (2018). **Learning to Select Computations.** arXiv:1711.06892v3. https://arxiv.org/abs/1711.06892. The BMPS feature policy uses VOI1, VPI, VPI-sub and computation cost, with constrained weights optimized by Bayesian optimization. The paper evaluates stopping, allocation between options, planning, and emergency management.
2. Sezener, E., & Dayan, P. (2020). **Static and Dynamic Values of Computation in MCTS.** Proceedings of UAI 2020, PMLR 124, 31–40. https://proceedings.mlr.press/v124/sezener20a.html. Static \(\phi_n\) and dynamic \(\psi_n\) value functions define one-step VOC-greedy computation selection; Dynamic VOC accounts for future computation effects and downstream action choice.
3. Russo, D., & Van Roy, B. (2017/2018). **Learning to Optimize via Information-Directed Sampling.** Operations Research 66(1), 230–252. https://doi.org/10.1287/opre.2017.1663. IDS minimizes squared expected instantaneous regret divided by mutual information between the optimal action and the next observation. The variance-based variant replaces mutual information with \(\operatorname{Var}(\mathbb E[R_a\mid A^*])\).
4. Guez, A., Silver, D., & Dayan, P. (2013). **Scalable and Efficient Bayes-Adaptive Reinforcement Learning Based on Monte-Carlo Tree Search.** Journal of Artificial Intelligence Research 48, 841–883. https://www.jair.org/index.php/jair/article/view/10861. BAMCP samples one MDP from the current posterior per simulation, holds it fixed for the simulated episode, uses MCTS/UCT and aggregates outcomes over posterior model samples.
5. Frazier, P. I., Powell, W. B., & Dayanik, S. (2009). **The Knowledge-Gradient Policy for Correlated Normal Beliefs.** INFORMS Journal on Computing 21(4), 599–613. https://doi.org/10.1287/ijoc.1080.0314. The v6 Bernoulli implementation uses the corresponding one-step expected improvement in the best posterior-mean terminal decision for its independent conjugate case.

## Scope note

The v6 implementations are deliberately task-specific. They do not claim to reproduce every domain, approximation, or experimental result in these papers. Deviations and validation requirements are listed in `Baseline_Fidelity_Register.md` and `Algorithm_Implementation_Notes.md`.


## Additional adjacent work verified on 1 December 2026

- Muppidi et al. (2026), *Finding the Time to Think: Learning Planning Budgets in Real-Time RL*, arXiv:2606.26463. This is direct adjacent work on learned, state-dependent planning-time allocation in real-time environments. It weakens any broad claim that AETHER uniquely adapts computation budgets; AETHER must distinguish its information-vs-computation component estimands and shared multi-project allocator, and compare against a learned gating baseline where feasible. https://arxiv.org/abs/2606.26463
- Magnino et al. (2026), *Learning Robot Metareasoning: Adaptive Computation Budgets for Real-Time Control*, arXiv:2610.23662. This learns state-dependent solver budgets in a semi-Markov control formulation; it is relevant to the THINK and runtime story. https://arxiv.org/abs/2610.23662
- Massas & Indelman (2026), *Scalable Robust MCTS with Anytime Deterministic Optimality Guarantees*, arXiv:2610.15461. CAR-MCTS provides deterministic anytime bounds and root-action certification for robust MDP planning. It is a relevant stopping/certification comparator where robust uncertainty-set assumptions can be matched, not a direct EVPI/R_comp baseline. https://arxiv.org/abs/2610.15461
- Kowalski et al. (2026), *Dynamic Resource Allocation for Ensemble Determinization MCTS*, arXiv:2607.13007. It reallocates simulations across determinization trees using simulation-level knowledge-gain signals, directly relevant to the shared-budget/search-allocation claim. https://arxiv.org/abs/2607.13007
- Wang et al. (2026), *R^3-Bench: LLMs Struggle with Resource-Rational Reasoning under Shared Budgets*, arXiv:2608.16033. It studies shared budgets across six-problem suites and finds that equal allocation can beat human/model contest allocations in several settings. It is not the same domain, but it is important adjacent evidence that shared-budget allocation is an active topic and that equal split is a serious baseline. https://arxiv.org/abs/2608.16033
- Jung, Shi & Zhang (2025), *FutureWeaver: Planning Test-Time Compute for Multi-Agent Systems with Modularized Collaboration*, arXiv:2512.11213. It addresses fixed-budget compute allocation in multi-agent workflows; compare conceptually, while distinguishing LLM collaboration/token budgets from Bayesian planning/simulation budgets. https://arxiv.org/abs/2512.11213


## Core adjacent work added after the novelty audit — 1 December 2026

6. Hay, N., Russell, S., Tolpin, D., & Shimony, S. E. (2012). **Selecting Computations: Theory and Applications.** Proceedings of UAI 2012, PMLR R10:344–353. https://proceedings.mlr.press/r10/hay12a.html. Provides a Bayesian metalevel framework for selecting simulations/computations and finite-sampling results; directly relevant to THINK.
7. Lin, C. H., Kolobov, A., Kamar, E., & Horvitz, E. (2015). **Metareasoning for Planning Under Uncertainty.** IJCAI 2015, 1601–1608. https://ijcai.org/proceedings/2015/229. Formalizes general metareasoning for MDP planning, develops BRTDP-based approximations, and introduces a metareasoning-gap measure. This is especially close to AETHER's computation-policy gap and stopping motivation.
8. Budd, M., Lacerda, B., & Hawes, N. (2024). **Stop! Planner Time: Metareasoning for Probabilistic Planning Using Learned Performance Profiles.** AAAI 2024, 38(18), 20053–20060. https://doi.org/10.1609/aaai.v38i18.29983. Learns performance profiles to decide whether to continue planning or execute and how to tune the planner.
9. Diaz, V., & Ghate, A. (2025). **Information-Directed Policy Sampling for Episodic Bayesian Markov Decision Processes.** IISE Transactions 57(8), 905–919. https://doi.org/10.1080/24725854.2024.2392663. Directly relevant to Bayesian information acquisition at the policy level; it narrows any broad novelty claim for PROBE.
10. Veiga, T., & Renoux, J. (2023). **From Reactive to Active Sensing: A Survey on Information Gathering in Decision-theoretic Planning.** ACM Computing Surveys 55(13s), Article 280. https://doi.org/10.1145/3583068. Use for the active-sensing and information-gathering related-work section.


## Primary-source URLs for the core baselines

11. Guez, A., Silver, D., & Dayan, P. (2013). **Bayes-Adaptive Monte-Carlo Planning.** Journal of Artificial Intelligence Research 42, 95–137. Author PDF: https://www.gatsby.ucl.ac.uk/~dayan/papers/guez_jair2013.pdf. NeurIPS 2012 conference version: https://proceedings.neurips.cc/paper/2012/hash/35051070e572e47d2c26c241ab88307f-Abstract.html.
12. Sezener, E., & Dayan, P. (2020). **Static and Dynamic Values of Computation in MCTS.** UAI 2020, PMLR 124:31–40. https://proceedings.mlr.press/v124/sezener20a.html.
13. Russo, D., & Van Roy, B. (2018). **Learning to Optimize via Information-Directed Sampling.** Operations Research 66(1), 230–252. DOI: https://doi.org/10.1287/opre.2017.1663.
14. Callaway, F., Gul, S., Krueger, P. M., Griffiths, T. L., & Lieder, F. (2018). **Learning to Select Computations.** UAI 2018 / arXiv:1711.06892. https://arxiv.org/abs/1711.06892.

- Russo, D. and Van Roy, B. (2017/2018). *Learning to Optimize via Information-Directed Sampling*. Operations Research 66(1), 230–252. Original PDF: https://web.stanford.edu/~bvr/pubs/IDS.pdf
  - Defines IDS using squared expected regret over mutual information about the optimal action; also defines the variance-based information proxy as the posterior variance of the conditional expected reward given the optimal action.
