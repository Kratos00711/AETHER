# AETHER v6.70 — Current Status

**Increment:** optional process-tree RSS/NVML GPU sampling, native VOC/BAMCP/UCT workload counters, and synthetic resource-parity preflight.

## Validation
- Targeted tests: **66 passed** across v6.70/v6.69/v6.68/v6.64 resource groups.
- Full integrated suite: **NOT RUN / NOT VERIFIED**.
- NVML GPU sampling unavailable in this environment (`pynvml` not installed); GPU memory remains None.
- Process-tree RSS sampled with psutil; sampled peak may miss short-lived peaks.
- No full benchmark, h=25 DP sweep, DQN 5M-step training, confirmatory seed generation or confirmatory run.
- No gate promotion.

See `docs/review/AETHER_v6_70_GPU_Sampling_Native_Search_Units_and_Parity_Preflight.md` and `STATE_v6_70_CONTINUATION.md`.
