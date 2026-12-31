# AETHER v9.31 — BMPS source-grounded protocol closure addendum

**Parent:** v9.30 dual-metric and Track B baseline audit  
**Active branch:** `current/v6.2`  
**Classification:** primary-source protocol clarification; development gate only. No confirmatory runs or seeds.

## 1. Primary-source reinspection

The UAI 2018 paper *Learning to Select Computations* was re-opened and inspected at Sections 4.2.1–4.2.3. The paper specifies the Bernoulli metalevel task with independent Beta beliefs initialized at Beta(1,1), one Bernoulli observation per computation, computation reward `-lambda`, terminal reward equal to the largest posterior mean, `k in {2,3,4,5}`, horizon `h=25` with the final metalevel action forced to STOP, and computation costs spanning `10^-4` to `10^-1`. It reports 10 BO iterations of 1,000 episodes, five best weight vectors assessed over 5,000 additional episodes with the best selected, and 2,000 test episodes per cost/arm-count combination.

The paper does **not** print an exact discrete cost vector in the prose inspected. Figure 3a has a logarithmic cost axis with labelled ticks, but those axis ticks do not establish the exact underlying evaluated points. Therefore the seven-point log-spaced vector in the local protocol remains a declared replication grid, not a recovered author grid.

## 2. Shortlist budget interpretation

The sentence says the five best weight vectors were evaluated over 5,000 more episodes and the one performing best was selected. The most literal operational reading is **5,000 episodes per shortlisted vector**, because each vector's average return is compared. However, the paper does not explicitly say whether the same episode set is reused across candidates or whether 5,000 is a pooled total. We therefore freeze neither as an author fact.

For transparent replication, the protocol must report two named variants:

- `shortlist_per_candidate_5000`: each of the five candidates is evaluated on 5,000 episodes; use common random numbers across candidates where the environment permits, and disclose this coupling.
- `shortlist_pooled_total_5000`: 5,000 total evaluation episodes are allocated across the five candidates; disclose allocation and candidate-selection uncertainty.

The primary BMPS replication variant is `per_candidate_5000` as the literal reading, while `pooled_total_5000` is a required sensitivity analysis. Neither variant may be described as definitively canonical.

## 3. Optimizer and feature Monte Carlo status

The paper identifies Bayesian optimization for direct policy search, but the inspected main-text specification does not fix the local GP kernel, acquisition function, candidate pool, initialization, weight parameterization, or feature Monte Carlo sample count. These remain implementation choices. Freeze them as an explicit reproducibility configuration, run sensitivity checks, and label the result **paper-aligned implementation**, not author-code reproduction.

## 4. Cost-grid policy

The confirmatory replication protocol shall use the predeclared seven-point log-spaced grid spanning `1e-4` through `1e-1` as a **replication design choice**. It must not imply that these are the exact paper points. A secondary sensitivity should include the figure's labelled decade values `1e-4`, `1e-3`, `1e-2`, `1e-1` where supported by the task implementation. The two grids must be separately labelled; no post hoc grid selection is allowed.

## 5. Confirmatory freeze requirements still open

This addendum resolves how ambiguities will be represented, not the empirical or execution gates. Before Stage 3:

1. Freeze exact local BO/GP/acquisition/init/MC settings and seeds for tuning, selection, and test as separate streams.
2. Implement both shortlist-budget variants and a deterministic audit proving the per-candidate and pooled episode counts.
3. Run feature-MC decision-stability sensitivity on development-only states; publish action-flip rates and uncertainty, without using confirmatory test outcomes to tune settings.
4. Freeze both cost grids and label their provenance.
5. Complete matched resource accounting across tuning, candidate training, shortlist evaluation, and held-out testing.
6. Obtain independent source-semantic review.
7. Request explicit authorization before generating fresh confirmatory seeds or running Stage 3.

## 6. Gate decision

**Partial closure only.** The primary-source audit now grounds the benchmark structure and explicitly resolves the handling of unresolved cost-grid and shortlist-budget ambiguities. Exact author cost points, exact author optimizer settings, author MC settings, matched resource parity, independent review, and paper-scale reproduction remain unestablished. No superiority claim and no confirmatory comparison are authorized.

## Primary source

Callaway, F., Gul, S., Krueger, P., Griffiths, T. L., & Lieder, F. (2018). *Learning to Select Computations*. UAI 2018, Sections 4.2.1–4.2.3. https://www.auai.org/uai2018/proceedings/papers/269.pdf
