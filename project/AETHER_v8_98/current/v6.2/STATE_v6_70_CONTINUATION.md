# AETHER v6.70 Continuation State

Active branch: `current/v6.2`. Historical P0–P11, Track A, Track B v4/v5 and prior evidence remain frozen/read-only.

## Completed
Optional process-tree RSS and NVML GPU sampler; native VOC/BAMCP/UCT workload adapters; resource schema search counters; synthetic parity preflight tests.

## Validation
Targeted tests: 66 passed across v6.70, v6.69, v6.68, and v6.64 resource-accounting groups. Full integrated suite not run.

## Unresolved
NVML GPU sampler not exercised without pynvml/GPU; sampled RSS may miss peaks; BAMCP/UCT primitive transition counts are not measured; VOC nested MC draw totals remain None. No cross-method benchmark or confirmatory run.

## Next
Audit the full baseline resource contract for method-specific semantics, add adapter tests for any remaining comparators only where valid counters are exposed, and obtain independent review before benchmark authorization.
