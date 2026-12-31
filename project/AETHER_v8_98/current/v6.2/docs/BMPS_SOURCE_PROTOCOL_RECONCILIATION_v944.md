# BMPS source-to-protocol reconciliation

**Purpose:** record what the primary paper states and what remains a local replication choice. This is a source audit, not independent review or author-code reproduction.

## Primary source

Callaway, Gul, Krueger, Griffiths, and Lieder, “Learning to Select Computations,” UAI 2018, Section 4.2. The official paper is [UAI 2018 proceedings PDF](https://www.auai.org/uai2018/proceedings/papers/269.pdf); supplementary material is [official UAI supplement](https://auai.org/uai2018/proceedings/supplements/Supplementary-Paper269.pdf).

## Source statements supported by the paper

For the Bernoulli metalevel probability model, the paper states:

- independent Beta beliefs initialized with `alpha_i = beta_i = 1`;
- `k` object-level actions from 2 through 5;
- total metalevel horizon `h = 25`, with termination as the last action;
- computation costs ranging from `10^-4` through `10^-1`;
- BMPS training with 10 iterations of 1,000 episodes each;
- evaluation of the five best weight vectors using 5,000 additional episodes, followed by selection of the best;
- evaluation of each policy over 2,000 test episodes for each cost/action-count combination.

The paper's main text gives the cost **range**, not an exact discrete list. Figure 3 plots a log-spaced sequence whose approximate values are `10^-4`, `3.2×10^-4`, `10^-3`, `3.2×10^-3`, `10^-2`, `3.2×10^-2`, `10^-1`; the intermediate values are a figure-based reconstruction, not a textual author specification. Therefore the seven-point vector used in the local protocol is a defensible replication choice, but must not be described as an exact author-disclosed vector without supporting source code or clarification.

The phrase “evaluated the average returns of the five best weight vectors over 5,000 more episodes” does not explicitly state whether 5,000 is per weight vector or shared across the shortlist. The local v9.32 protocol implements both interpretations: `per_candidate_5000` as the declared primary operational variant, and `pooled_total_5000` as a sensitivity variant. The selected primary is a project protocol choice, not an unambiguous fact established by the paper text.

## Current protocol mapping

| Element | Paper evidence | Current AETHER status |
|---|---|---|
| Initial prior | Beta(1,1) per action | Specified in local protocol |
| Action counts | 2–5 | Specified |
| Horizon | 25 total meta-actions, last action STOP | Specified |
| Cost | Range 1e-4 to 1e-1 | Range specified; exact discrete vector reconstructed from figure/local design |
| BO training | 10 × 1,000 episodes | Specified in local protocol |
| Top-five selection budget | 5,000 additional episodes | Number specified; per-candidate versus pooled remains textually ambiguous; both implemented |
| Test budget | 2,000 per cost/action-count cell | Specified |
| Exact author implementation | Paper description only; author code not present in reviewed archive | Not established |

## Closure status and owner action

This reconciliation narrows the P1 uncertainty but does not close it. Keep both shortlist variants available and report them distinctly. The methods owner must confirm whether the v9.32 per-candidate primary is the intended AETHER protocol; if exact paper reproduction is claimed, obtain/source the authors' implementation or other primary evidence for the discrete cost vector and shortlist evaluation allocation. Independent source-semantic review remains required before confirmatory use.
