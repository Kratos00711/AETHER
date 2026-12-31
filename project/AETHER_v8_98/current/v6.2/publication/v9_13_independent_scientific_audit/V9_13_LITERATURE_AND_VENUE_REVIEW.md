# AETHER Track B v4 — literature, methods and venue review (v9.13)

**Date:** 6 December 2026  
**Purpose:** distinguish established related methods from the narrower contribution actually supported by Track B v4; record current publication requirements without pretending a venue has been selected.

## 1. Literature map and comparator implications

| Work | What it studies | Relationship to Track B v4 | Correct treatment |
|---|---|---|---|
| Russell & Wefald (1991), rational metareasoning | Computation as an action whose value depends on its effect on eventual decisions | Foundational framing for value-of-computation | Cite as foundational theory; do not claim the general idea is new |
| Hay et al. (2012), *Selecting Computations* | Bayesian metalevel decision theory for selecting computations, including Monte Carlo selection | Direct theoretical foundation for finite computation selection | Discuss as prior theory; not an implemented benchmark comparator |
| Callaway et al. (2018), BMPS | Learned domain-general metalevel policy for stopping, allocation and planning | Very close adjacent work because it explicitly learns computation-selection policies | A faithful implementation is absent; retain as an excluded comparator and make no superiority claim |
| Sezener & Dayan (2020), static/dynamic VOC in MCTS | Non-myopic computation values for MCTS, including future computations and non-immediate actions | The closest named adjacent work for delayed computation value in planning | Discuss as the most direct algorithmic comparison still missing; v4's exact parity chain is not an MCTS benchmark |
| Russo & Van Roy (2018), IDS | Balances expected regret and information gain in online optimization/bandits | Related information-allocation perspective, but its action-selection objective differs from metalevel computation allocation | Do not use IDS as a proxy for computation allocation without a faithful reformulation and implementation |
| Guez, Silver & Dayan (2013), BAMCP | Bayes-adaptive RL planning under model uncertainty using sampled models and MCTS | Related Bayesian planning under uncertainty, but not a direct substitute for finite computation control | Do not claim comparison or superiority; a faithful BAMCP implementation remains future work |

Primary public records checked:
- Hay et al. (2012), PMLR: https://proceedings.mlr.press/r10/hay12a.html
- Callaway et al. (2018), PMLR UAI 2018 volume R16: https://proceedings.mlr.press/r16/
- Sezener & Dayan (2020), PMLR: https://proceedings.mlr.press/v124/sezener20a.html
- Russo & Van Roy (2018), *Operations Research*: https://doi.org/10.1287/opre.2017.1663
- Guez et al. (2013), JAIR: https://doi.org/10.1613/jair.4117

The public PMLR metadata for Callaway et al. lists pages 775–784. Retain the manuscript's matching PMLR pagination and cite the PMLR proceedings record as the primary metadata source.

## 2. What the current evidence can support

The defensible contribution is a deliberately constructed synthetic proof-of-mechanism: a complementary diagnostic chain in which parity accuracy remains at chance until both noisy bits are acquired, plus a four-project shared-budget allocation task. The corrected internal replication supports the expected finite-horizon and allocation effects inside that construction.

The current evidence does **not** support:
- novelty of rational metareasoning, VOI/VOC, adaptive stopping, or information-directed allocation as general ideas;
- superiority over BMPS, dynamic VOC, canonical IDS, or BAMCP;
- generalization to real-world agents, applications, or external datasets;
- claims that the oracle allocator is deployable;
- production latency claims from a local Python timing harness.

A stronger follow-up should implement BMPS and dynamic VOC from their original sources, define objective-compatible IDS and BAMCP comparisons only where scientifically meaningful, and compare at both equal query budgets and equal end-to-end compute budgets. A pair-aware fixed baseline should be primary in a follow-up because round-robin equal split is structurally disadvantaged by indivisible complementary pairs.

## 3. Verification, validation and reproducibility

NIST's verification/validation distinction is useful here: verification asks whether the code correctly implements the mathematical model; validation asks whether the model adequately represents the intended real-world use. The corrected Bellman recursion, posterior calculations, allocation API audit and clean-room reproduction provide computational verification for the specified synthetic model. They do not validate that model as a representation of real-world decision processes. See NIST IR 8298: https://nvlpubs.nist.gov/nistpubs/ir/2020/NIST.IR.8298.pdf

The corrected replication was run from a standalone implementation in a separate clean-room directory. The five raw outcome JSON files matched byte-for-byte. The corrected G4 tuning/held-out output also matched byte-for-byte in a separate clean-room directory. This is an internal independent-implementation reproduction, not an unaffiliated laboratory replication. A domain expert or external researcher still needs to reproduce the study independently.

## 4. Statistical reporting standards applied

The audit reports effect estimates, paired standard deviations, percentile bootstrap confidence intervals, exact binomial sensitivity intervals for the two-point G1/H2 outcomes, test statistics and Holm-adjusted p-values. The H3-versus-fixed-prior comparison is explicitly secondary/exploratory and not added to the primary family.

The ASA statement cautions that p-values do not measure effect size or the probability that a hypothesis is true, and that selective reporting undermines inference. The manuscript therefore emphasizes effect sizes, uncertainty intervals, the complete registered family, limitations, and the original evaluator defects—not p-values alone. See Wasserstein & Lazar (2016): https://doi.org/10.1080/00031305.2016.1154108

The corrected H3/H4 reward estimand is shared by design. H4 adds a runtime requirement; it is not an independent reward replication. Holm adjustment was applied conservatively with the H3 outcome p-value appearing for both H3 and H4.

## 5. Venue-specific requirements: NeurIPS 2026 as an example only

No venue has been selected. Therefore, Gate 5 cannot be passed yet. If NeurIPS 2026 Main Track is selected, its current handbook states:

- main text is limited to 9 content pages, including figures and tables;
- references, optional appendices and the mandatory checklist do not count toward that limit;
- submissions must use the current-year LaTeX style and be anonymized, including supplementary material and code;
- supplementary code/data may be submitted as a single ZIP up to 100 MB;
- the checklist must be completed;
- authors must follow its policy on use of agents/LLMs in implementing the method, while basic code assistance and editing support do not need to be documented; authors remain responsible for all paper content.

Official handbook: https://neurips.cc/Conferences/2026/MainTrackHandbook  
Checklist: https://neurips.cc/public/guides/PaperChecklist  
Code/data policy: https://neurips.cc/public/guides/CodeSubmissionPolicy

The current corrected generic PDF is 12 pages on US Letter paper. It is **not** NeurIPS formatted and is not submission-compliant for that venue. If NeurIPS is selected, the main text must be condensed to nine content pages, converted to the 2026 style, anonymized, and accompanied by the checklist and an anonymized supplement. The full AETHER workspace is not an appropriate reviewer supplement; prepare a focused, rights-cleared package.

## 6. Human and institutional decisions that cannot be fabricated

Before submission, the authors must supply and approve:
- final author list, order, affiliations, and contribution statements;
- funding and conflict declarations;
- institutional IP/public-release permission and third-party asset license checks;
- any required institutional ethics or exemption statement (the reported experiments are synthetic and use no human participants, but institutional policy still governs);
- the venue-specific tool-use declaration, if required;
- independent domain-expert and statistical review sign-off.

No AI system can honestly certify these on behalf of the authors or institution.
