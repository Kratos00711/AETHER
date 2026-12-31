# P9 E3 runtime amendment 1 — 29 November 2026

## Trigger

The one-shot P9 orchestrator completed E1 and E2, then exceeded the 300-second
command execution limit during E3. The usage ledger recorded E3 as `started`
and no E3 result file was produced. The exact subset of E3 scenario seeds
consumed before termination cannot be established from a completed output.

## Seed handling

All original E3 seed streams are therefore retired, not replayed. This includes
all four equal-simulation-budget N roots and the equal-wall-clock root from the
P8 manifest. The original E3 ledger entry is preserved as
`abandoned_no_retry`. The original P8 manifest itself remains byte-identical.

Amendment 1 uses a fresh independent seed family with entropy `2026112923`.
Exact scenario seed lists and config/source hashes are in
`prereg/amendment_E3_v1.json`.

## What changes and what does not

**Changed:** only E3 seed roots and execution handling (run as a background
process so the interactive command timeout does not terminate the experiment).

**Unchanged:** N={4,16,64,256}; paired seed counts {117,117,117,40}; 30 ticks;
all five allocation methods; equal total simulation budget; 0.5-second
allocator-call equal-wall-clock comparison with 30 seeds per N; normalization;
primary contrast; bootstrap slope analysis; and all method implementations.

No parameter tuning, baseline deletion, sample-size reduction, or outcome-based
exclusion is permitted. The P8 `prereg-freeze` tag and original E1/E2 results
remain intact. E4–E7 still use their original P8-frozen, untouched test seeds.

## Execution and reporting

The amended runner is `scripts/run_phase9_e3_amendment.py`; it writes
`results/phase9/E3_ALLOCATOR_CONFIRMATORY_RESULTS_AMENDMENT_1.json`. The
continuation orchestrator `scripts/run_phase9_remaining.py` then runs E4–E7
once, without replaying E1/E2 or original E3. The amended run is logged as
`E3_AMENDMENT_1` in the P9 usage ledger. The final P9 run index cites E1/E2
original results, E3 amendment 1, and E4–E7 original results.

This is a documented execution amendment, not a change to the scientific
hypothesis or primary estimand. The P8 master plan and pre-registration remain
unchanged; the amendment supplements the operational record.
