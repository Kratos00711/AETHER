# v9.14 RNG source inventory drift note

The v7.30 source-audit test expected 33 top-level files in `current/v6.2/experiments`. The current v9.14 workspace contains 38 top-level Python experiment scripts. The audit builder dynamically scans all current top-level scripts and reports 38 entries; the older launcher seed inventory still contains 15 RNG-bearing source records. No prior inventory record was removed (all 15 remain present).

The former hard-coded test count of 33 was stale after subsequent experiment-script additions. The test has been updated to assert the current count of 38 while retaining the separate 15-entry historical RNG inventory assertion. This is a test expectation maintenance change, not evidence that the 15-source launcher inventory has been expanded or that all 38 scripts are confirmatory. The audit's `confirmatory_authorization` remains false, and every source requires its own protocol/seed provenance review before any confirmatory execution claim.
