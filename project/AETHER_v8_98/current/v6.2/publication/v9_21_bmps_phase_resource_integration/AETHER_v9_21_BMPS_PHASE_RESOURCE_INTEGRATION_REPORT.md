# AETHER v9.21 — BMPS Paired Runner Phase-Resource Integration

**Branch:** `current/v6.2`  
**Classification:** development instrumentation only; not a confirmatory protocol or benchmark result.

## Delivered

- Added `src/aether_v6/bmps_paired_resource_runner_v921.py`.
- Added `tests/test_bmps_paired_resource_runner_v921.py`.
- Added `results/dev/bmps_paired_resource_smoke_v921.json`.
- Preserved the v9.20 shared latent Beta(1,1) world and pre-generated per-arm potential Bernoulli outcomes.
- Captures setup, policy-inference, simulated-environment-update, and terminal-scoring durations, plus an ordered, hash-bound phase event trace.
- Emits validated `ResourceRecord` vectors for BMPS and the v9.19 AETHER candidate.

## Measurement semantics and limits

The whole-pair pipeline wall time and current-process CPU time are shared measurements, deliberately copied into both method records with explicit notes. They are **not** per-method end-to-end costs and must not be used to claim resource parity. Per-method phase durations are directly timed within each policy's own execution. RSS, GPU memory/time, and native posterior-draw counts remain `null`; they are not inferred from configured Monte Carlo sample counts. The phase trace includes real ordered events and a SHA-256 digest.

The adapter remains `aether_one_step_evpi_candidate_v919`: a one-step expected EVPI-reduction candidate. No explicit finite-computation regret `R_comp`, multi-step value-of-computation planner, or independent semantic approval is added here. Therefore this is not a validated implementation of the complete AETHER THINK–PROBE–ACT framework.

## Validation

- Focused v9.21 + v9.20 + v9.19 tests: **16 passed**.
- BMPS test family (`PYTHONPATH=src pytest -q tests/test_bmps*.py`): **112 passed, 1 warning** in 5.91 s.
- The warning is the existing scikit-learn Gaussian-process `WhiteKernel` noise-level convergence warning in `test_bmps_protocol_v616.py`.
- Development smoke seed: 921; 2 arms; horizon 5; cost 0.01; 256 configured MC samples per policy. Full output is retained in `results/dev/bmps_paired_resource_smoke_v921.json`.

## Explicitly not done

- No confirmatory seed generation or benchmark-scale run.
- No method-level matched wall-clock/CPU/RSS comparison; the pipeline-level CPU/wall figures are shared across the paired run.
- No semantic approval of the candidate's mapping to AETHER or representation of `R_comp`.
- No BMPS shortlist ambiguity resolution or protocol freeze.

## Next gates

1. Independent domain review must approve/reject the candidate's semantic mapping and decide whether `R_comp` is represented. If not, keep the policy named and scoped as a one-step EVPI-reduction candidate.
2. Add per-policy isolated-process execution and measurement if method-specific end-to-end CPU/RSS/wall-clock comparisons are needed.
3. Freeze BMPS benchmark semantics, tuning/shortlist interpretation, candidate precision/stability checks, primary estimand, paired analysis, and caps before requesting confirmatory authorization.
4. Do not generate confirmatory seeds until those gates are closed and the user explicitly authorizes the run.
