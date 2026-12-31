# AETHER Current Status — v9.14

**Active development branch:** `current/v6.2`  
**Canonical historical baseline:** complete v9.11 + v9.13 master archive  
**Current revision:** v9.14 paired null/positive-control paper revision

## Completed
- Integrated Track A's preregistered null result with Track B v4 as a deliberately designed positive-control benchmark; no pooling or reversal claim.
- Reframed the manuscript as a benchmark/evaluation paper.
- Promoted the pair-aware fixed-prior comparator to the principal fixed reference; [2,2,1,1] equal split is secondary.
- Added an explicit post-hoc exploratory reanalysis: dynamic minus pair-aware fixed-prior +0.03018, 95% bootstrap interval [0.01893, 0.04178], n=64. Not preregistered as primary.
- Removed superiority claims against BMPS, dynamic VOC, canonical IDS, BAMCP and external systems.
- Abstract states corrected Track B run is internal replication, not independent confirmation.
- No external testbed was run; external validity remains unknown.
- Full `current/v6.2` suite: 1,479 passed, 0 failed, 1 warning in 161.48s. No pytest timeout. See v9.14 test report and raw output.

## Integrity
- v9.13 source manuscript, original Track A manuscript, frozen preregistration, raw outcomes, original seeds and prior audit records remain preserved.
- Test maintenance: v7.30 inventory test expected 33 experiment scripts; current workspace contains 38. The dynamic audit already covered all 38. Test expectation updated to 38; prior 15-source RNG inventory unchanged and drift documented.
- External independent replication, expert review, author declarations, institutional/IP release and venue compliance remain open.

## Next
1. Independently preregister and execute the pair-aware fixed-baseline comparison on a new seed family if a confirmatory claim is desired.
2. Add a real external testbed only after domain, data rights, protocol, outcome and comparator scope are agreed.
3. Implement BMPS/dynamic VOC faithfully in a separate study if literature-comparator superiority is a goal; do not use proxies.
4. Complete human/institutional release gates and select a target venue before submission formatting.
