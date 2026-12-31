# AETHER v8.94 — BBRL Paper Protocol Reconstruction and Pilot Readiness

**Date:** 2026-12-05  
**Parent:** v8.93  
**Active development line:** `current/v6.2`

## 1. Executive result

The BBRL 2016 protocol has now been reconstructed from the uploaded article, official S1–S3 supplements, the exact BBRL 2.0 source archive's bundled Lua experiment configuration, and its command-line manual. The reference configuration supplies concrete values for the six experiment conditions, MDP sample counts, trajectories per MDP, discount, horizon, thread count, safe simulation, compression, and backup/refresh cadence. This is a protocol reconstruction and preflight, **not yet an empirical reproduction**.

Machine-readable record: `experiments/BBRL_PAPER_PROTOCOL_v894.json`.

## 2. Script-faithful benchmark matrix

| Benchmark | States × actions | Accurate prior → test | Inaccurate prior → test | MDPs | γ | T |
|---|---:|---|---|---:|---:|---:|
| GC | 5 × 3 | GC → GC | UGC → GC | 500 | 0.95 | 250 |
| GDL | 9 × 2 | GDL → GDL | UGDL → GDL | 500 | 0.95 | 250 |
| Grid | 25 × 4 | Grid → Grid | UGrid → Grid | 500 | 0.95 | 250 |

Each experiment samples 500 MDPs and one trajectory per MDP. The reference Lua options specify one thread, compressed outputs, refresh every 60 seconds, backups every 900 seconds, and attempt to enable safe simulations. However, source inspection finds a wiring mismatch: `--safe_simulations` is consumed by `newExperiment()`, while `makeInit.lua` omits it and `makeRE.lua` places it only on `run_experiment`. The later flag does not override the serialized experiment setting; script-generated experiments therefore have `safeSim=false`. The reference `makeRE.lua` does not pass `--seed`; the CLI supports an optional seed. Thus the original run's exact RNG seed/streams are not recoverable from the checked-in scripts.

## 3. Paper-core agent search spaces

The 2016 paper compares eight named agent families: Random, ε-Greedy, Soft-max, OPPS-DS, BAMCP, BFS3, SBOSS, and BEB. The source config contains explicit parameter grids. Their full values are in the JSON manifest. Key points:

- ε-Greedy: ε = 0.0 to 1.0 in 0.1 increments.
- Soft-max: τ = 0.05, 0.10, 0.20, 0.33, 0.50, 1, 2, 3, 5, 25.
- OPPS-DS: F2–F6; `n_draws` is the implementation parameter corresponding to the paper's UCB1 draw budget β. Config also sets `c=660`, features `QMean QSelf QUniform`, γ=0.95, and T from the experiment.
- BAMCP: K in low/high groups `[1,500,1250,2500]` and `[5000,10000,25000]`; D in `[15,25,50]`.
- BFS3: K low/high groups `[1,500,1250]` and `[2500,5000,10000]`; C in `[2,5,10,15]`; D in `[15,25,50]`.
- SBOSS: ε low/high groups `[1,0.1,0.01,0.001]` and `[1e-4,1e-5,1e-6]`; δ low/high groups `[9,7,5,3,1,0.1,0.01,0.001]` and `[1e-4,1e-5,1e-6]`. Preserve low/high config blocks; do not silently form cross-group combinations absent from the scripts.
- BEB: β = `[0.25,0.5,1,1.5,2,2.5,3,4,8,16]`.

The scripts also configure ANNAgent, which appears in the BBRL 2.0 code/configuration but is not among the paper's 2016 comparison families. It is excluded from the paper-core replication.

## 4. Evaluation and timing semantics

The paper evaluates discounted return from one trajectory per sampled MDP, truncated at T, and reports the empirical mean over N MDPs. It reports a 95% interval as mean ± 2·SD/√N. Offline training time is stored with the agent artifact; online timing is recorded per trajectory because precise per-decision timing is difficult. The paper explicitly says no computation budget is supplied to agents: elapsed time is analyzed after execution. This is distinct from AETHER's prospective matched-budget evaluation and must not be conflated with it.

## 5. Important unresolved discrepancies

1. **Horizon:** source Lua configs set T=250 for every benchmark. The paper also states ε=0.01 and gives a reward-bound-based formula for T. The available artifacts do not explain the relationship; v8.94 preserves the script value and flags the discrepancy.
2. **F5 formula count:** the article states F5 has k=1210; a source comment in `agents.lua` says `-- 226, 1208`. Controlled generation with seed 894200 and the documented F5 settings produced 1210 formula lines, matching the paper cardinality. Exact historical formula membership remains unknown because the original seed/generated F5 file is absent.
3. **Seed:** no seed is specified in the article or generated run script, despite CLI support for `--seed`. Controlled reruns will use preregistered explicit seeds and be labelled as seeded reruns, not bitwise recovery of the historical run.
4. **Raw MDP returns:** confirm native output retains stable MDP identity and per-MDP discounted return before scaling.
5. **Statistical test:** S3's paired sampled Z-test has already been transcribed with its printed dispersion ambiguity preserved; it is not interchangeable with the paper's separate marginal 95% confidence interval.

## 6. Native pilot result

A preliminary native smoke test completed on GC with one sampled MDP, one trajectory, `RandomAgent`, γ=0.95, T=250, one thread, and explicit seeds (894000/894001). A subsequent corrected run passed `--safe_simulations` at experiment creation (the stage where the native code consumes it); its one-MDP return was 23.9548 and online time was 0.0109863 ms per trajectory. The corrected three-MDP diagnostic also serialized safeSim=true and confirmed three positional reward vectors of 250 rewards each. All configure/build/generation/offline/run/decompression commands exited 0. The one-MDP confidence interval is degenerate and is **not inferential evidence**. This is a smoke test only, not a paper reproduction or baseline result.

The decompressed native result stores the sampled MDP list and reward lists. Source inspection shows `saveTraj=false` unless `--save_trajectories` is passed; therefore the reference script stores reward sequences, not full transition trajectories. Reward sequence index aligns with the MDP list index. No explicit stable external MDP ID is embedded.

**Protocol reconstruction: PASS WITH OPEN DISCREPANCIES.**  
**Native smoke test: PASS.**  
**3-MDP alignment diagnostic: PASS.** **Corrected safe-simulation pilot: PASS.** **500-MDP benchmark pilot: NOT YET RUN.** F2–F5 formula-set generation completed with seed 894200 and yielded 12, 43, 226, and 1210 formula entries respectively. F6 generation did not complete within 120 seconds or a second 240-second cap; this is recorded as TIMEOUT, not failure.

The checked-in Lua pipeline contains a safe-simulation flag wiring defect, recorded as GAP-06 in the protocol manifest. The corrected safe pilot is a controlled diagnostic, not a claim that the original scripts behaved as intended. The native binary was built from a disposable copy of the preserved source archive, with only `-std=gnu++11` appended to the top-level CMake CXX flags. Source bytes remain unchanged. Exact commands, binary hashes, toolchain, stdout/stderr, exit statuses, raw serialized outputs, parser output, and SHA-256 are preserved under `external_evidence/BBRL/native_pilot_v894/`. Formula-generation artifacts and F6 timeout evidence are under `external_evidence/BBRL/formula_generation_v894/`.

## 7. Source evidence

- Article: Sections 3.2 (evaluation protocol), 4 (CLI workflow), 5.1 (agents and parameter values), 5.2 (benchmarks), 5.3 (results/timing).
- S1: Algorithms 1–11, including BFS3/FSSS, SBOSS and BEB pseudocode.
- S2: formal GC/GDL/Grid FDM concentration and reward definitions.
- S3: paired sampled Z-test, including its one-sided hypothesis and 1.645 threshold at 95%.
- BBRL 2.0 `experiments_accurate.lua`, `experiments_inaccurate.lua`, `experiments_options.lua`, `agents.lua`, `formula_sets.lua`, `makeInit.lua`, `makeOL.lua`, `makeRE.lua`, and `doc/command-line manual (BBRL-DDS).txt`.

## 8. Validation

Source-script assertions: 12 passed. Focused BBRL/FDM regression: **343 passed, 910 deselected**. The v8.94 protocol, formula-generation, result-parser, and safe-simulation wiring tests pass.
