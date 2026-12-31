# AETHER v6.70 — Optional GPU Sampling, Native Search Units and Parity Preflight

## Scope
Builds on v6.69 without launching benchmark-scale or confirmatory workloads.

## Changes
- `resource_sampling_v670.py`: optional psutil process-tree RSS sampling and optional NVML process GPU-memory sampling. Missing dependencies, permissions or devices yield `None`, never zero.
- Isolated command harness samples the fresh worker and its descendants. RSS is a sampled sum over the process tree; it is not an OS-exact high-water mark. Detached descendants can still escape observation. NVML sampling is limited to matching PIDs on the selected device.
- `baseline_workload_instrumentation_v670.py`: native VOC computation, BAMCP simulation/node and finite-horizon UCT simulation/node counters.
- Resource schema adds `search_simulations` and `search_nodes_expanded` without reinterpreting `inference_actions`.
- Synthetic multi-method parity preflight validates complete measurements and shared manifests/fingerprints/caps.

## Measurement semantics
VOC selected computations, BAMCP root-sampled simulations, and UCT simulations are distinct native work units. Search-node counts are algorithm-specific. They must not be treated as interchangeable units or collapsed into a single scalar cost. The parity preflight is eligibility validation, not proof of scientific equivalence.

## Limitations
- NVML/pynvml is optional and was not available in the current validation environment; GPU memory therefore remains unmeasured in tests.
- RSS is sampled and can miss short peaks; sampled process-tree RSS is not directly identical to `ru_maxrss`.
- BAMCP/UCT native counters are reported; detailed primitive transition counts remain uninstrumented.
- VOC nested Monte Carlo draw totals remain unreported rather than inferred from a partial formula.
- No full suite, full benchmark, h=25 DP, 5M-step DQN, confirmatory seed generation or confirmatory run was performed.
