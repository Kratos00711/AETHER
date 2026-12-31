# External Comparator Review Handoff — v7.58

**Status:** PENDING_NOT_OBTAINED  
**Purpose:** Independent review of comparator implementation fidelity and reference-case evidence.  
**Use:** Development engineering review only; not confirmatory evidence.

## Requested reviewer qualifications

A reviewer should have demonstrated research or engineering experience in Bayesian optimization / metareasoning, Bayesian bandits, or Bayes-adaptive planning. A reviewer must disclose conflicts, prior involvement, and any use of AI-assisted analysis.

## Review questions

1. Does the BMPS Section 4.2 model reference implement the stated Beta-Bernoulli metalevel transition, terminal utility, computation cost and mandatory STOP semantics?
2. Does the production BMPS learned policy remain appropriately distinguished from the exact reference solver?
3. Are the IDS posterior optimal-arm probabilities, regret gaps, mutual information and variance proxy computed according to their declared definitions?
4. Is the production KG implementation correctly described as one-step independent Beta-Bernoulli KG, rather than correlated-normal or finite-horizon KG?
5. Are the Gaussian KG equation test and Beta-Bernoulli production implementation kept distinct?
6. Does the Dynamic VOC quadrature reference faithfully validate only the declared fixed-partition independent-Gaussian model?
7. Does the BAMCP tiny Arena oracle independently implement the finite-horizon Bayes-adaptive problem, and are its limits correctly stated?
8. Are any material source deviations, unsupported canonical claims, missing edge cases or hidden dependencies present?
9. What additional reference cases or code changes are required before G4 comparator eligibility could be reconsidered?

## Required reviewer response

- Reviewer name and institutional/professional affiliation
- Date and version/hash of reviewed packet
- Relevant expertise and conflict-of-interest declaration
- Exact files and tests reviewed
- Findings by comparator family (pass / conditional / fail)
- Severity-ranked issues with file and line references
- Reproduction commands and environment
- Signed statement that review was conducted independently

## Included artifacts

- `docs/AETHER_v7_54_to_v7_58_Canonical_Reference_Expansion.md`
- `src/aether_v6/canonical_reference_registry_v754.py`
- `src/aether_v6/bmps_paper_reference_v755.py`
- `src/aether_v6/gaussian_kg_reference_v756.py`
- `src/aether_v6/bamcp_exact_reference_v749.py`
- `src/aether_v6/voc_reference.py`
- `tests/test_canonical_reference_cases_v754_v758.py`
- `diagnostics/CANONICAL_REFERENCE_AUDIT_v758.json`

## Non-claims

This handoff does not claim that an external reviewer has been contacted, accepted, completed the review, or endorsed the work. It does not promote G4, certify canonical parity, or authorize confirmatory experiments.
