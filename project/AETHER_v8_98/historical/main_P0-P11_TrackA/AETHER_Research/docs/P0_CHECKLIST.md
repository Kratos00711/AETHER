> **Historical status note (28 Nov 2026):** This checklist records the P0-only state on 27 Nov 2026. Its statement that P1 had not started is not the current project status; see `docs/PROJECT_STATUS_AS_OF_2026-11-28.md`.

# Phase 0 acceptance checklist — Python 3.13.5 release

**Audit date:** 27 November 2026. **Scope:** Phase 0 only; Phase 1 has not started.

## Original master-plan P0 gate

Original gate: repository/CI/environment lock, claim chart v1, first search log, alerts and draft pre-registration; acceptance criterion is at least five nearest papers per C1–C6, each read and not guessed.

| Item | Status | Evidence / limitation |
|---|---|---|
| Repository and source layout | PASS | Complete Phase 0 project tree; original master plan preserved in `source/`. |
| CI workflow | PASS (configured) | GitHub Actions workflow targets Python 3.13.5 and runs tests/checkers. Remote GitHub execution is not claimed unless a workflow run exists. |
| Python target | PASS locally | Actual interpreter is CPython 3.13.5; `.python-version`, package metadata and CI agree. This is an explicit owner-directed override of the source plan's Python 3.11 default. |
| Dependency lock | PASS for local Linux x86_64 CPython 3.13.5 package set | `requirements-py313.lock` pins core, dev and build dependencies; installed versions checked. It is not a portable hash-locked lock and does not cover all OS/architectures. Native `uv.lock` was not produced because uncached resolver metadata could not be fetched in the container. |
| Claim chart | PASS | C1–C6 each has five distinct nearest references, with title, difference, verdict, source sections and date. No “NO MATCH FOUND” claim is made. |
| Paper reading gate | PASS at documented main-text level | Five distinct papers per claim have main-text reviews across problem, method/theory, results/evaluation and discussion/conclusion. Appendices and every cited reference were not exhaustively read; exact coverage is in `novelty/reading_log.md`. |
| First literature search log | PASS as an auditable first-pass log | Exact queries, surfaced references and screening notes recorded; counts are not invented where the search interface did not expose them. |
| Database breadth | PARTIAL | Search-engine site filters and publisher records were checked for Google Scholar, Semantic Scholar, DBLP, ACM DL, IEEE Xplore and arXiv; this is not equivalent to authenticated, manual, exhaustive searches inside each portal. |
| Literature alerts | PREPARED; account activation outstanding | RSS/OPML feed subscriptions and alert links supplied. No account login or alert creation is claimed. User must import/activate in an account. |
| Draft pre-registration | PASS as draft | H1–H5 and master-plan metrics preserved; no test seeds generated and protocol not frozen. |
| Independent red-team review | OUTSTANDING external action | Reviewer request template is ready; no faculty/senior review can be claimed until a real reviewer completes it. |
| Mathematical/T1 owner decisions | OUTSTANDING owner approval before P1 | All proposed changes are itemized in the final report and risk register; no change is silently frozen. |

## Test evidence

- Python runtime: `3.13.5`.
- Dependency consistency: `pip check` and lock-vs-installed checker.
- Tests: `python -m pytest -q`.
- Artefact gate: `python scripts/check_phase0.py`.
- Package compile: `python -m compileall -q src tests scripts`.
- Installation: `python -m pip install --no-build-isolation --no-deps -e .` (when run in the active environment).
- Archive: create ZIP, extract to a clean directory, repeat tests and checks there.

Tests validate Phase 0 artifacts, mathematical identities/counterexamples and configuration consistency. They do not prove estimator unbiasedness, implement TRIAGE, prove novelty, or substitute for external review.

## Final status

**The documented five-paper-per-claim reading/chart requirement and local Python 3.13.5 engineering checks are marked passed.** The broader literature search is a first-pass review, not an exhaustive systematic review; personal-account alerts and independent faculty review remain external actions. No empirical result exists. P1 remains blocked on the owner decisions listed in `docs/PHASE0_FINAL_REPORT.md`.
