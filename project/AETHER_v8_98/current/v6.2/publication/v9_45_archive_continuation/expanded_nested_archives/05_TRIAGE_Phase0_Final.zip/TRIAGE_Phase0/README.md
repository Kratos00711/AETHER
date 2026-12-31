# TRIAGE — Phase 0 research and engineering package

**Release:** Phase 0 v1.1  
**Date:** 27 November 2026  
**Validated runtime:** CPython 3.13.5  
**Status:** Claim-chart/read-log gate completed at documented main-text level; broad external review tasks remain. P1 has not started.  
**Implementation status:** No TRIAGE planner, T1 environment, exact oracle, estimator or empirical result exists.

## Project question

Can a simulation-based planning agent separate regret attributable to limited computation under its current opponent posterior from regret attributable to uncertainty about the opponent itself, then use those estimates to allocate a finite simulation budget across independent agents?

TRIAGE uses THINK (additional computation), PROBE (information-gathering action), and ACT (commit). These broad ingredients already have substantial prior art. This package does not claim novelty or performance.

## Start here

1. `docs/PHASE0_FINAL_REPORT.md` — audit conclusion, math issues, T1 proposal and owner decisions.
2. `docs/P0_CHECKLIST.md` — acceptance-gate status.
3. `novelty/claim_chart.md` and `.csv` — five nearest main-text-reviewed papers per claim.
4. `novelty/reading_log.md` and `search_log.csv` — reading coverage, query and search provenance.
5. `docs/phase0_risk_register.md` and `docs/P0_DEVIATIONS.md` — mathematical risks and Python 3.13.5 override.
6. `prereg/prereg_v0_draft.md` — H1–H5 copied from master plan, draft only.

## Python 3.13.5 setup

Use the exact Python 3.13.5 runtime indicated by `.python-version`. The `requirements-py313.lock` file pins the Linux x86_64 CPython 3.13.5 core, test and build dependency closure. It is a version lock, not a wheel-hash or cross-platform lock.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements-py313.lock
python -m pip check
python -m pip install --no-build-isolation --no-deps -e .
python -m pytest -q
python scripts/check_phase0.py
python scripts/check_runtime_lock.py
```

macOS/Linux:

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements-py313.lock
python -m pip check
python -m pip install --no-build-isolation --no-deps -e .
python -m pytest -q
python scripts/check_phase0.py
python scripts/check_runtime_lock.py
```

Optional Parquet output is not part of Phase 0; install the `parquet` extra (pyarrow) only when the implementation needs it. See `docs/P0_DEVIATIONS.md` for the reason the original Python 3.11 requirement was overridden and why no native `uv.lock` is claimed.

## Phase 0 content

- Original source master plan (preserved verbatim): `source/TRIAGE_Master_Plan_v1.md`.
- Research report, design and risk register: `docs/`.
- Six-claim chart, literature library, reading log and search log: `novelty/`.
- Prepared arXiv OPML feeds and reviewer request template: `novelty/`.
- Draft preregistration and candidate T1 configs: `prereg/`, `configs/`.
- Artefact/math tests and CI: `tests/`, `.github/workflows/`.

## Key research conclusion

The strongest hypothesis is not that any one of THINK, PROBE, ACT or resource allocation is new. It is that a well-defined opponent-model EVPI / finite-computation action-selection regret decomposition can be estimated accurately and improve shared-budget allocation across independent agents. C5 (PROBE) has especially high overlap with IDS, BAMCP and Bayesian opponent-aware planning. Treat the entire contribution as unproven until the tests and comparisons are done.

## Important boundary

Phase 0 contains only research design and software-quality scaffolding. No TRIAGE algorithm has been implemented. No experiment result exists. The T1 design and estimator corrections require project-owner approval before P1.
