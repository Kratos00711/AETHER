# BMPS/depth-2 resource-only development pilot (32 paired worlds)

**Classification:** development resource measurement only. No rewards were saved or compared; no policy superiority analysis.

- Manifest SHA-256: `91a1272e11f838cad51606fba4ef274acfaea8abf2e40c04e5db4dfc1c8b384b`; literal overlap with the archive candidate inventory: 0.
- Paired worlds: 32; method order alternated 16/16; registered BMPS uint32 handoffs: 450.
- All 64 method runs completed and all per-world resource ceiling audits passed. Each ran in a fresh spawned process on the same local platform.
- Shared ceilings: 120 seconds wall, 120 CPU seconds, and 2,000,000,000 bytes RSS. These are development smoke ceilings, not study-approved caps.

| Method | Median wall seconds | Wall range | Median CPU seconds | CPU range | RSS median MiB | RSS range MiB | Inference-action range | Native work range/unit |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| bmps | 2.178 | 2.000–2.437 | 1.883 | 1.797–2.219 | 151.7 | 151.1–152.2 | 5–24 | 7680–36864 / bmps_posterior_arm_draws |
| depth2 | 1.956 | 1.851–2.082 | 1.844 | 1.672–1.969 | 151.0 | 150.5–151.6 | 2–11 | 81–324 / bounded_depth2_dp_states |

The two native counters are intentionally not converted to a shared work scalar: BMPS posterior arm draws and depth-2 DP states are unlike units. These records only establish that the isolation and measurement pipeline ran under the stated ceilings. One platform and one horizon/cost/arm condition do not establish resource equivalence or general parity. See `RESOURCE_ONLY_RESULT.json` for full per-world records and failure/timeout fields.
