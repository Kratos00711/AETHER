# IDS / V-IDS Mixture Optimizer Audit — v6.7

Date: 2026-12-01  
Classification: development-only; not preregistered or confirmatory.

## 1. Mathematical target

Given per-action expected regret `delta[a] >= 0` and information `g[a] >= 0`,
the IDS action distribution minimizes

\[
\Psi(p)=\frac{(p^\top\Delta)^2}{p^\top g},
\qquad p\in\Delta(\mathcal A).
\]

Russo and Van Roy's Algorithm 3 computes the minimum by enumerating action
pairs and solving the one-dimensional mixture probability for each pair.
See the original paper, Section 6.2 / Algorithm 3. This is the target for the
mutual-information IDS information vector. The same ratio optimizer can be
used with a nonnegative variance-information vector, but the resulting
V-IDS policy remains the variance-based approximation, not mutual-information
IDS.

## 2. Source-level issue and repair

The previous implementation used bounded scalar numerical optimization
(`minimize_scalar`) for each pair. It also floored every information
denominator at `1e-12`, which obscured the distinction between:
- zero regret and zero information (defined here as ratio zero); and
- positive regret and zero information (infinite ratio).

The pair objective is

\[
f(q)=\frac{(d_j+q(d_i-d_j))^2}{g_j+q(g_i-g_j)}.
\]

Its interior stationary point, when the denominator terms are non-degenerate,
is

\[
q^*=\frac{(g_i-g_j)d_j-2(d_i-d_j)g_j}
{(d_i-d_j)(g_i-g_j)}.
\]

The implementation now evaluates both endpoints and this analytic stationary
point for every pair. It validates vector shape, finiteness, and
non-negativity, and uses explicit zero-denominator semantics. This removes
optimizer tolerance and denominator-floor artifacts. If every feasible
mixture has positive regret and zero information, it returns a deterministic
valid distribution while the diagnostic ratio is explicitly infinite.

## 3. Independent validation

Added `tests/test_ids_optimizer_v67.py`:
- compares the analytic pair optimizer with a dense independent grid over
  every pair for k=2,3,4,5;
- tests zero-information and zero-regret conventions;
- rejects malformed, nonfinite and negative inputs;
- checks support size is at most two for selected solutions;
- ensures information-ratio diagnostics do not conceal zero information.

An additional 2,500-case randomized stress test used k=2,3,4,5,8, regret
values sampled on [0,1], and information values sampled log-uniformly from
1e-8 to 10. The analytic pair result was compared with an independent
enumeration of every pair's endpoints and closed-form stationary point.
Maximum absolute objective discrepancy: approximately 5.9e-11; no cases
exceeded the predeclared numerical tolerance.

This is an independent implementation check of the pairwise optimizer, not
an independent proof of the two-action support theorem. The pairwise
reduction follows the published IDS algorithm. No empirical policy-level
regret comparison is included here.

## 4. Gate decision

**G4 remains OPEN.** The optimizer is now independently checked over a
broad randomized numerical grid, but IDS/V-IDS posterior feature fidelity,
canonical policy replication, matched tuning budgets, and runtime overhead
still require work. No confirmatory seeds were generated.
