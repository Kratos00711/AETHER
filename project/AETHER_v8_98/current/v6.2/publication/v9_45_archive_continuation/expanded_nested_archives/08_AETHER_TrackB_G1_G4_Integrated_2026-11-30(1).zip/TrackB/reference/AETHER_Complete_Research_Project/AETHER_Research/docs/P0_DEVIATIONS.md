# Phase 0 deviations and explicit decisions

Date: 27 November 2026

## Runtime override

The supplied master plan specifies Python 3.11. The project owner subsequently explicitly instructed that Phase 0 be completed and tested using Python 3.13.5. This package therefore targets CPython 3.13 (the local validation interpreter is exactly 3.13.5), and CI is pinned to Python 3.13.5. The original master plan is preserved byte-for-byte in `source/TRIAGE_Master_Plan_v1.md`; its 3.11 line is not silently edited. This is a user-authorized environment deviation, not an unrecorded correction.

## Dependency lock format

The available environment contains CPython 3.13.5 and the resolved installed dependency closure. A fully pinned `requirements-py313.lock` is supplied for the Linux x86_64 CPython 3.13.5 environment. A native `uv.lock` was not generated: uv's resolver could not retrieve uncached package metadata in this container. The pip requirements lock pins package versions but is not a hash-locked, cross-platform lock. CI will re-resolve no versions because every runtime/test/build package in this lock is exact-pinned; wheel hashes and non-Linux platforms remain outside the lock's guarantee.

## Research design proposals not approved

The contextual-Dirichlet T1 simplification, cyclic payoff matrix, uniform prior, horizon candidates, corrected finite-compute regret target and detailed covariance/Monte-Carlo treatment are explicit proposals only. They do not change the master plan's frozen hypotheses, environment rules or metrics. Owner approval is required before P1.

## External tasks

No account credentials were available to create alerts inside the researcher's arXiv/Semantic Scholar accounts, and no faculty/senior researcher was available to perform an independent red-team review. Ready-to-import RSS/OPML feeds, saved search links and a reviewer request template are supplied. These external tasks are not marked complete.
