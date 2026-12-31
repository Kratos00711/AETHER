# AETHER v8.01–v8.04 — expanded BBRL conformance and evidence batch

This batch deliberately expands each checkpoint into a usable subsystem with a library module, regression tests, and a command-line entry point. All new validation is local fixture/infrastructure validation. It does not substitute for a verified upstream BBRL checkout or native algorithm comparison.

## v8.01 — Request/response protocol envelope

Adds a versioned JSON protocol with run identity, protocol version, requested method set, bounded case count, case-set digest, deterministic request digest, and response identity checks. The validator distinguishes transport/identity validation from semantic correctness. CLI: `tools/build_bbrl_protocol_request_v801.py`.

## v8.02 — Extended semantic contract

Adds finite-value checks, regret non-negativity, discount-factor domain, resource-counter validation, declared-budget overrun rejection, action-probability normalization, per-row SBOSS posterior normalization, and BFS3/FSSS lower/upper-bound ordering. These are schema/consistency checks, not proofs of algorithm semantics. CLI: `tools/validate_bbrl_extended_record_v802.py`.

## v8.03 — Paired analysis

Adds strict case/seed/budget alignment, duplicate and missing-pair rejection, per-pair deltas, deterministic case-set digest, a seeded percentile paired-bootstrap interval with mean, median, and sample standard deviation, plus an exact two-sided paired sign test that reports wins/losses/ties while excluding ties from the test denominator. The output is explicitly labelled a development interval, not confirmatory evidence. CLI: `tools/analyze_bbrl_paired_records_v803.py`.

## v8.04 — Content-addressed evidence ledger

Adds canonical JSON digests, provenance classes, pinned-source requirements for native evidence, paired-summary requirement for confirmatory-class packaging, tamper detection, and hard-coded refusal to claim algorithm parity or research-gate promotion. CLI: `tools/build_bbrl_evidence_ledger_v804.py`.

## Validation limits

An end-to-end synthetic integration fixture now exercises case-set hashing → protocol request/response binding → extended semantic checks → paired analysis → evidence-ledger creation and verification. The new tests exercise synthetic local records only. No upstream source was acquired, no BBRL native binary was executed, no author-code parity was established, no confirmatory experiment was run, and no gate status changes. A provenance label of `confirmatory` is only an evidence-ledger input contract; it does not make evidence scientifically confirmatory by itself. Independent preregistration, execution, audit, and gate criteria remain necessary.
