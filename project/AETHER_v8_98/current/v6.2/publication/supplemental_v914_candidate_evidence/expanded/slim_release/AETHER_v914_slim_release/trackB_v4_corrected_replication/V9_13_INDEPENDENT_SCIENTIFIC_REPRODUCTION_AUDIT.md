# AETHER v9.13 — Independent Scientific Reproduction and Publication-Gate Audit

**Date:** 6 December 2026  
**Active branch:** `current/v6.2`  
**Study audited:** Track B v4  
**Classification:** corrected internal independent-implementation replication; not an unaffiliated external-lab replication  
**Historical preservation:** original P0–P11, Track A, Track B v1–v4, frozen preregistration, original raw results and original execution ledger are preserved unchanged.

## Executive verdict

The corrected internal replication is complete and the corrected numerical criteria pass in the specified synthetic environment. The audit also found and formally documented an important information-leakage defect in the original Track B v4 evaluators. The original G1 and H2 evaluators used latent quality directly when valuing policy reward, even though the controller only observes a noisy screen. The original G4 depth-3 tuning/held-out evaluator had the same defect. Those original G1/H2/G4 estimates are retained as historical evidence but are **not valid evidence for public-observation policy performance** and are excluded from the corrected manuscript's inferential claims.

A correction protocol and G4 addendum were written before generating fresh seed families. The corrected implementation independently reimplemented the posterior, finite-horizon Bellman value, adaptive stopping, allocation rules, reward estimands and statistical analysis. It does not import the frozen v4 evaluators or the prior post-run analysis script. Five corrected raw outcome JSON files reproduced byte-for-byte in a separate clean-room directory; corrected G4 output also reproduced byte-for-byte in a separate clean-room directory.

**This does not make all six publication gates complete.** Gates 1–3 pass computationally within this internal audit, but unaffiliated external replication and independent expert sign-off remain outstanding. Gate 4 is partial pending author/institutional declarations. Gate 5 is blocked until a target venue is selected. Gate 6 is internally packaged but still needs rights approval and a persistent public archive/DOI.

## 1. Source and provenance audit

### Frozen v4 source

- Original frozen source verification: **PASS**; exact file set and all 45 hash-bound inputs match.
- Frozen v4 source unit tests: **16 passed**.
- Original seed/ledger protocol is preserved. The immutable frozen ledger and mutable execution ledger remain separate.
- Original execution integrity record reports 356 primary roots consumed once and 39 reserves unused. This is a provenance result, not proof that every evaluator measured the intended estimand.

### Corrected replication seed provenance

- New replication roots: 5,356 across G1, G2, G3, H2, H3/H4 and 5,000 timing pairs.
- Corrected G4 roots: 16 tuning + 16 held-out.
- Historical JSON files scanned: 2,031.
- Historical seed values scanned: 10,519.
- Overlap between new replication seeds and historical seed values: **0**.
- Overlap between corrected G4 seeds and historical seed values: **0**.
- Overlap between the two new seed families: **0**.
- New seed values are unique within and across groups.

### Clean-room reproduction

- G1, G2, G3, H2 and H3/H4 raw outcome JSONs: exact SHA-256 match between the primary run and a separate clean-room directory.
- Corrected G4 output: exact SHA-256 match between the primary run and a separate clean-room directory.
- Timing measurements are machine/load-dependent; do not expect the timing summary to be byte-identical on other machines.

## 2. Critical defects found in the original evaluators

| Original evaluator | Defect | Scientific consequence | Corrective action |
|---|---|---|---|
| G1 | Candidate reward calculated from latent `high/low` quality instead of observed screen posterior | Gives the candidate privileged information unavailable to its policy | Recomputed candidate with exact Bellman recursion conditioned only on the screen |
| H2 | Full diagnostic accuracy calculated from latent quality after screen | Overstates/changes public-observation stopping value and paired utility | Recomputed adaptive and fixed policies using posterior expected reward conditional on screen |
| G4 depth-3 | Depth-3 tuning and held-out value calculated from latent quality | Invalidates original depth-3 tuning/held-out scores | Re-ran 16-root tuning and 16-root held-out evaluation with posterior-conditioned values |
| Original analysis outputs | Summary and post-run analysis scripts used different one-sided test implementations (sign-flip vs t-test), yielding different p-values | Ambiguous primary inferential record | Corrected protocol now declares paired t-tests as primary, bootstrap intervals for estimation, and Holm for H2/H3/H4; original outputs retained and disclosed |

The original G3/H3/H4 allocator controller receives public screen observations and stakes through the public state; latent quality is used only by the evaluator to calculate reward. The corrected implementation re-ran those comparisons on fresh roots as an independent consistency check.

## 3. Mathematical and algorithmic correctness audit

### 3.1 Posterior and parity value

With prior `P(Z=high)=0.5`, symmetric screen sensitivity/specificity `0.95`, and `q_high=0.99`, `q_low=0.51`:

- `P(high | positive screen)=0.95`.
- `P(high | negative screen)=0.05`.
- Expected terminal accuracy after a positive screen and both diagnostics: `0.9562`.
- Expected terminal accuracy after a negative screen and both diagnostics: `0.5242`.
- Unconditional full-plan value: `0.7402`.
- B1 and depth-2 values: `0.5`, because at least one fair parity bit remains unobserved.
- `V_PI=1`, `EVPI=0.2598`, `R_comp=0.2402`, `R_total=0.5`; decomposition closure is exactly zero.

The identity `R_total = EVPI + R_comp` is valid here under the same posterior and payoff convention. It is an add-and-subtract identity, not a general decomposition for arbitrary posterior-sampled policies with action/model dependence.

### 3.2 Adaptive stopping

At query cost `0.03`, the fixed-budget expected net utilities for budgets 0–3 are `0.5000`, `0.4700`, `0.4400`, and `0.6502`; fixed-three is therefore the best fixed budget ex ante. The corrected adaptive policy continues after a positive screen and stops after a negative screen. Its exact expected net utility is `0.6681`, its expected query count is `2.0`, and its exact expected advantage over fixed-three is `0.0179`.

### 3.3 Allocation controller information boundary

The allocator's input is the public tuple of screen observations and known stakes. The latent quality tuple is held by the evaluator and used only to score the resulting allocation. The corrected implementation retains that separation. The equal-split comparator allocates diagnostic units `[2,2,1,1]` and completes two projects; the dynamic allocator uses three full diagnostic pairs. This structural complementarity makes equal split a weak comparator, so the secondary fixed-prior comparison is important and is reported separately as exploratory.

## 4. Corrected replication results

All intervals below are paired-root percentile bootstrap 95% intervals with 10,000 resamples unless otherwise stated. Standard deviations are across paired roots, not standard errors.

| Gate | Corrected result | Decision and scope |
|---|---|---|
| G1 | `n=64`; mean gain `+0.21995`; paired SD `0.21675`; bootstrap CI `[0.16595, 0.27395]`; one-sided t-test vs margin `0.02`: `t(63)=7.380`, `p=2.17e-10` | Pass for the synthetic parity chain. Exact binomial sensitivity CI `[0.16599, 0.27585]` also clears the margin. |
| G2 | 100 replications × 2,048 episodes; maximum RMSE upper 95% bound `0.01428`; maximum decomposition closure `0` | Pass for exact small-instance calibration only. |
| G3 | `n=64`; oracle minus equal split `+0.10827`; paired SD `0.07732`; CI `[0.09005, 0.12702]` | Pass as privileged oracle-headroom diagnostic only. |
| H2 | `n=64`; adaptive minus fixed-three `+0.02070`; paired SD `0.01782`; CI `[0.01622, 0.02517]`; `t(63)=18.270`, `p=3.63e-27`; Holm `1.09e-26`; observed queries `1.84375` vs 3 | Pass at query price `0.03`. Exact binomial sensitivity CI `[0.01604, 0.02508]`. |
| H3 | `n=64`; dynamic minus equal split `+0.09238`; paired SD `0.07025`; CI `[0.07559, 0.10916]`; `t(63)=10.519`, `p=8.37e-16`; Holm `1.67e-15` | Pass in the synthetic four-project allocation task. |
| H4 | Same reward estimand as H3; 5,000 timing pairs; p95 dynamic `0.133881 ms`, equal split `0.139188 ms`; no measured episode above 10 ms | Pass in this local Python timing harness. H4 is not an independent reward replication. |
| G4 | 16 tuning + 16 disjoint held-out roots; depth 3 and `w=0.5` selected on tuning; corrected held-out depth-3 mean `0.7402` | Pass as development-only restricted fidelity/tuning audit. |

### Stronger secondary comparator

On the same corrected H3/H4 roots, dynamic minus fixed-prior allocation was `+0.03018` (paired SD `0.04764`; bootstrap CI `[0.01893, 0.04178]`). This comparison was not the registered primary comparison and is explicitly exploratory. It is more informative than equal split alone because it reduces the effect-size gap associated with the pair-complementarity weakness of equal split.

## 5. Statistical interpretation and remaining limitations

- G1 and H2 are two-point outcomes conditional on the screen. Exact Clopper–Pearson sensitivity intervals were added and agree with the paired bootstrap intervals.
- G2 is a calibration experiment for known exact targets, not a general validation of the decomposition under model misspecification.
- H3/H4 share the same reward estimand and root family; H4 adds a timing criterion. They are not two independent reward replications.
- Holm correction is applied to the three declared H2/H3/H4 family entries. The duplicate H3/H4 reward p-value makes the correction conservative; it does not create independent evidence.
- The fixed-prior comparison is secondary/exploratory; it is not used to replace the preregistered equal-split baseline after seeing the results.
- The 10 ms cap is generous relative to measured local Python timings and does not imply deployment-level latency or hardware portability.
- The benchmark is synthetic and intentionally designed for complementary parity. No external validity is established.
- BMPS, dynamic VOC, canonical IDS and independent BAMCP are not faithfully implemented comparators. No superiority claim against them is permitted.
- Track A's five failed registered hypotheses remain historical negative evidence and are not pooled with Track B v4.
- The separate BBRL BEB/BFS3 confirmatory matrix remains unexecuted and is not part of this paper's results.

## 6. Literature review outcome

The literature review confirms that computation selection and non-myopic value-of-computation methods are established areas. Hay et al. provide a metalevel decision-theoretic foundation; Callaway et al. propose BMPS for learning computation-selection policies; Sezener & Dayan explicitly address non-myopic computation values in MCTS. IDS is an information-regret method for online optimization, while BAMCP is Bayesian model-based planning under model uncertainty. They are related but not interchangeable baselines. The manuscript correctly avoids claiming that the broad framework or these general ideas are new.

See `V9_13_LITERATURE_AND_VENUE_REVIEW.md` for primary-source links and publication implications.

## 7. Publication gate decision

| Gate | Current status | Remaining action |
|---|---|---|
| 1. Scientific reproducibility | Internal clean-room reproduction passed | Unaffiliated external researcher/lab reproduction remains desirable and uncompleted |
| 2. Statistical correctness | Computational audit passed | Independent statistician review/sign-off |
| 3. Technical correctness | Internal equation, posterior, Bellman, and information-boundary audit passed | Independent domain-expert review/sign-off |
| 4. Research integrity | Claim register and limitations completed | Authors must confirm authorship/order/contributions, funding, conflicts, ethics requirements, IP and public-release permissions |
| 5. Publication compliance | Generic 12-page PDF proof compiled | Select venue; apply its template, page limit, anonymity, references, checklist and supplement rules |
| 6. Final release | Internal source/data/protocol package prepared | Obtain approvals and create persistent public archive/DOI plus anonymized reviewer supplement if required |

**Final status: not yet submission-ready.** The computational and documentary work that can be completed internally has been completed. Human approvals, unaffiliated review, target-venue selection and rights clearance cannot be honestly fabricated by an automated audit.

## 8. Validation log

- Original v4 freeze verifier: passed.
- Original frozen-source unit tests: `16 passed`.
- New corrected-audit tests: `10 passed`.
- Focused current `current/v6.2` BBRL/evidence/paper regression: `537 passed in 15.06s`.
- Full `current/v6.2/tests` suite: did not complete within a 300-second execution window; it reached approximately 63%. No full-suite pass is claimed.
- Corrected manuscript PDF: XeLaTeX compilation passed; 12 pages on US Letter in generic layout.
- The PDF is not a target-venue submission format.
