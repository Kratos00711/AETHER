# AETHER Continuation State — v8.99

Continue from the full v8.99 workspace ZIP. Keep `current/v6.2` active; do not alter frozen P0–P11 or Track A evidence.

## Latest work
- v8.99 adds `current/v6.2/src/aether_v6/budgeted_subprocess_v899.py`.
- Tests: `current/v6.2/tests/test_budgeted_subprocess_v899.py`.
- Focused tests: `python -m pytest -q tests -k 'bbrl or fdm or budgeted_subprocess_v899'` → 354 passed, 910 deselected.
- Whole-phase cap only; not per-decision. Timeout output is retained diagnostically but invalidated for result analysis.
- cgroup-v2 reader exists, but current runtime's memory.peak is shared; do not report it as a run-specific high-water value.

## Next tasks
1. Integrate whole-phase cap into the existing native BBRL stage orchestration without changing source binaries.
2. Run deliberately short-cap smoke tests on actual BBRL commands; verify timeout cleanup, invalid-result rejection, and no orphan descendants.
3. Establish per-run isolated cgroup accounting before using OS high-water memory values.
4. Freeze comparison parameters and analysis plan before any confirmatory test-set runs.
5. Keep S3 notation ambiguity, F6 incomplete generation, and GAP-06 documented and unresolved until evidence resolves them.

## Evidence
No additional upload is required now. BBRL source, main article, and official S1–S3 supplements are already present in `external_evidence`.
