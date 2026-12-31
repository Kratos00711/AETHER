# BMPS vs depth-2 resource-only development pilot (v9.50)

**Classification:** development resource measurement only. No reward values were saved or compared; no superiority analysis. This is not canonical resource-parity approval.

- Fixed synthetic paired worlds: 4; arms=3, horizon=25, cost=0.01, BMPS MC=512
- Manifest SHA-256: `40bfaf53aab174a7e7c7c92743f6b9d7d3cbe254c8f76b68f6e3983e245e91df`; exact-literal overlap count against archive candidate inventory: 0
- Registered BMPS uint32 handoffs: 47; process-shared SQLite registry limited to this manifest/database.
- Each method ran in its own spawned process; order alternated BMPS-first and depth-2-first across four worlds. Shared timeout/resource ceilings were 120 seconds, 120 CPU seconds, and 2,000,000,000 bytes RSS.
- All eight method runs completed and the per-replicate resource audits passed those ceilings. The panel explicitly remains ineligible for canonical parity claims.

## Per-world resource records

| Replicate | Order | Method | Wall seconds | CPU seconds | Peak RSS MiB | Inference actions | Native work count | Native unit |
|---:|---|---|---:|---:|---:|---:|---:|---|
| 0 | bmps → depth2 | bmps | 2.121 | 1.953 | 151.7 | 9 | 13824 | bmps_posterior_arm_draws |
| 0 | bmps → depth2 | depth2 | 1.964 | 1.875 | 150.9 | 2 | 81 | bounded_depth2_dp_states |
| 1 | depth2 → bmps | depth2 | 1.912 | 1.812 | 150.5 | 6 | 189 | bounded_depth2_dp_states |
| 1 | depth2 → bmps | bmps | 2.344 | 1.891 | 151.7 | 24 | 36864 | bmps_posterior_arm_draws |
| 2 | bmps → depth2 | bmps | 2.045 | 1.844 | 151.7 | 4 | 6144 | bmps_posterior_arm_draws |
| 2 | bmps → depth2 | depth2 | 1.945 | 1.859 | 150.9 | 3 | 108 | bounded_depth2_dp_states |
| 3 | depth2 → bmps | depth2 | 1.929 | 1.781 | 151.1 | 5 | 162 | bounded_depth2_dp_states |
| 3 | depth2 → bmps | bmps | 2.065 | 1.797 | 151.7 | 7 | 10752 | bmps_posterior_arm_draws |

## Summary

| Method | Median wall seconds | Median CPU seconds | RSS range MiB | Actions range |
|---|---:|---:|---:|---:|
| bmps | 2.093 | 1.867 | 151.7–151.7 | 4–24 |
| depth2 | 1.937 | 1.836 | 150.5–151.1 | 2–6 |

Resource counts are method-specific: BMPS posterior arm draws and bounded-depth-2 DP states are not converted into a shared compute unit. The table is descriptive only; four worlds are insufficient for stable timing conclusions, the run is from one local platform, and the caps were smoke-test ceilings rather than approved study budgets. No policy reward, paired difference, MDE, or superiority statistic was computed.

The preserved `RESOURCE_ONLY_RESULT_AUDIT_REJECTED.json` records an initial audit rejection because equal-simulation mode required a homogeneous native-work cap, which is invalid for unlike BMPS draws and DP states. The corrected run uses a common wall-clock/CPU/RSS ceiling and leaves canonical parity false.
