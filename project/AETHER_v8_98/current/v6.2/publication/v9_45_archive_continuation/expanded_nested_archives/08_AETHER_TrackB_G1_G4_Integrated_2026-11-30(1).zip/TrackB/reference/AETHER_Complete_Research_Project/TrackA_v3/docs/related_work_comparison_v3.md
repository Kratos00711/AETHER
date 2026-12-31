# Track A v3 — closest related-work comparison

Review date: 30 November 2026. Scope: six closest works explicitly named by the independent review. This is a focused literature comparison, not an exhaustive systematic review.

| Work | Core problem and method | Main relevance to AETHER | Material difference / implication |
|---|---|---|---|
| Callaway et al. (2018), BMPS [3] | Learns a metalevel computation-selection policy from VOI1, VPI and subset-VPI features; evaluates stopping, allocating across options and planning; includes emergency-management application and metareasoning overhead. | Directly relevant learned metareasoning/allocation baseline. | AETHER did not include BMPS. Track A cannot claim comparative superiority; any future benchmark must include BMPS or explain a technically justified substitute. |
| Sezener & Dayan (2020) [6] | Explicit static and dynamic VOC in MCTS; dynamic treatment accounts for future computations and later actions; reports competitive planning results. | Closest VOC/MCTS comparison; exposes limitations of purely myopic KG/batch stopping. | AETHER's current R_comp/EVPI split is a diagnostic decomposition, not a replacement VOC theory. Compare estimands and action-value update assumptions explicitly. |
| Tuisov (2026) [13] | Terminally evaluated computation allocation as a metalevel MDP; Bellman equations for fixed/priced budgets and exact certification; links simple-regret VOC to knowledge gradient. | Very close general computation-allocation formalization. | Tuisov's framework excludes intermediate object-level rewards in its terminal-evaluation scope; AETHER's repeated interactive setting differs, but shared-budget allocation alone is not a novel distinction. Must discuss whether AETHER can be recast as a terminal objective over an episode. |
| Al Nazi & Dipta (2026), TRIAGE [14] | Prospective LLM portfolio planning: task selection, ordering and per-task token allocation before execution; normalized against random and oracle plans. | Similar high-level prospective shared-resource allocation and naming collision. | Domain, resource unit and execution semantics differ: LLM solvability/cost and token budgets versus opponent-model planning and simulation budgets. Avoid implying equivalence; descriptive paper title is appropriate. |
| Muppidi et al. (2026) [17] | State-dependent planning-budget gating in variable-delay real-time RL; environment advances while agent deliberates; tested across real-time games and cross-GPU setup. | Highlights wall-clock/latency as a real decision cost, not just simulation count. | AETHER's E3 equal-time measure only measured allocator-call time, not full decision delay or environment evolution. This is a clear limitation, not a claim of distinction. |
| Massas & Indelman (2026) [18] | Robust MCTS with deterministic anytime bounds on unsampled trajectory contributions; root-action certification and policy evaluation under transition uncertainty. | Relevant alternative stopping/certification mechanism in costly search. | Objective is robust MDP value certification under uncertainty sets, not posterior expected EVPI/R_comp. Could be a baseline only if uncertainty assumptions and benchmark match. |

## Additional relevant close work

- Goodman & Lucas (2020) [15] compare MCTS and rolling-horizon evolutionary search under varying opponent-model accuracy in a simplified RTS game. They find different sensitivity to opponent-model error and show that modelling opponent actions inside MCTS can be more robust than supplying an inaccurate explicit model. This supports careful joint treatment of model uncertainty and search, but does not study shared computation allocation.
- Sezener (2018) [20] is a master's thesis, not a standalone peer-reviewed conference paper. It develops static/dynamic VOC in MDP planning and VOC-guided MCTS; cite it as a thesis/preprint record and cite the later peer-reviewed Sezener & Dayan paper [6] for the UAI publication.

## Manuscript changes

Section 2 of `TrackA_Manuscript_Draft_v3.md` now explains the objectives, methods, overlap and limitations of each close work. It explicitly acknowledges missing BMPS, dynamic VOC, canonical IDS and independent BAMCP comparisons. No novelty or superiority claim is added.

## Sources consulted

- Callaway et al., UAI 2018 full proceedings PDF: https://www.auai.org/uai2018/proceedings/papers/269.pdf
- Sezener & Dayan, PMLR 124 paper page: https://proceedings.mlr.press/v124/sezener20a.html
- Tuisov, arXiv:2607.27871: https://arxiv.org/abs/2607.27871
- Al Nazi & Dipta, arXiv:2605.13414: https://arxiv.org/abs/2605.13414
- Muppidi et al., arXiv:2606.26463: https://arxiv.org/abs/2606.26463
- Massas & Indelman, arXiv:2610.15461: https://arxiv.org/abs/2610.15461
- Goodman & Lucas, arXiv:2006.08659 and author institutional record: https://arxiv.org/abs/2006.08659 ; https://www.seresearch.qmul.ac.uk/cmai/people/slucas
- Sezener, arXiv thesis record and author CV: https://arxiv.org/abs/1811.03035 ; https://cargo.erensezener.com/Sezener-Resume.pdf
