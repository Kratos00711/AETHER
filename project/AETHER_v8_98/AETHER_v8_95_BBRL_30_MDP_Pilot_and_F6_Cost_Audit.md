# AETHER v8.95 — BBRL 30-MDP Native Pilot and F6 Cost Audit

**Date:** 2026-12-05  
**Parent:** v8.94  
**Active development line:** `current/v6.2`

## 1. Executive result

A preregistered native execution/serialization pilot completed for GC, GDL, and Grid with 30 MDPs per benchmark (90 total), one trajectory per MDP, RandomAgent, discount 0.95, horizon 250, one thread, explicit seeds, and safe simulations enabled at experiment creation. All acceptance gates passed. This validates the native pipeline and result parser across all three benchmark structures; it is **not** a comparative agent evaluation or reproduction of the paper's 500-MDP experiments.

Focused regression: **346 passed, 910 deselected**.

## 2. Preregistered pilot design

The preregistration was written before execution at `external_evidence/BBRL/native_pilot_v895/PREREGISTRATION_v895.md`.

| Benchmark | MDPs | Generation seed | Run seed | Agent | Safe mode |
|---|---:|---:|---:|---|---|
| GC | 30 | 895100 | 895101 | RandomAgent | true |
| GDL | 30 | 895200 | 895201 | RandomAgent | true |
| Grid | 30 | 895300 | 895301 | RandomAgent | true |

All conditions used one trajectory per MDP, γ=0.95, T=250, one thread, and the matching accurate benchmark distribution. RandomAgent does not use a learned prior; this pilot does not claim to compare accurate and inaccurate priors.

## 3. Acceptance results

For every benchmark, the parser verified:

- `mdp_count = rList_count = nextMDP = 30`;
- all 30 reward vectors contain exactly 250 rewards;
- γ=0.95 and horizon=250;
- `safeSim=true` serialized in the experiment;
- zero trailing bytes after parsing;
- every generation, offline-learning, run, and decompression command exited 0.


| Benchmark | MDP / reward vectors | Safe mode | Mean discounted return | SD (descriptive) | Range |
|---|---:|---:|---:|---:|---:|
| GC | 30 / 30 | true | 29.6437 | 10.0085 | 16.4245–61.2575 |
| GDL | 30 / 30 | true | 2.8616 | 1.0376 | 0.7501–5.1856 |
| Grid | 30 / 30 | true | 0.1503 | 0.3687 | 0–1.6608 |

Returns are descriptive diagnostics only. No inferential tests were run, no cross-benchmark comparisons are intended, and these means must not be compared to the paper's optimized-agent results.

## 4. Safe-simulation protocol decision

Maintain two explicitly distinct protocol modes:

1. **Script-faithful historical mode:** preserve the checked-in Lua script behavior, including the GAP-06 mismatch that leaves serialized `safeSim=false` because `--safe_simulations` is passed at run time rather than experiment creation.
2. **Corrected controlled mode:** pass `--safe_simulations` to `--new_experiment`, producing `safeSim=true` in serialized experiment files.

The v8.95 pilot uses corrected controlled mode. It does not rewrite the historical script or erase GAP-06. Any future reproduction report must state which mode it used.

## 5. F6 formula-generation cost audit

The native generator in `src/Utils/src/Formula/Formula.cpp` enumerates every token sequence of each length from 1 through `maxSize`; the formula-set config contains 3 variables plus 11 operators, i.e. 14 token symbols. The loop therefore considers:

- F5: Σ(14^k, k=1..5) = **579,194** token sequences;
- F6: Σ(14^k, k=1..6) = **8,108,730** token sequences;
- the added size-6 layer alone: **7,529,536** sequences.

This is a 14× increase in the highest-length layer from F5 to F6. The implementation creates token/formula objects and tests each candidate, then reduces the surviving formulas using 1,000 random points. This source-level complexity explains why F6 is materially more expensive, but does not by itself prove the exact cause of the earlier timeout. F6 remains **TIMEOUT / INCOMPLETE**; no substitute formula set has been fabricated and no reduced candidate is presented as the paper's F6.

## 6. Reproduction status and next gate

- Protocol reconstruction: PASS WITH OPEN DISCREPANCIES.
- Native 1-/3-MDP smoke and alignment: PASS.
- Native 30-MDP-per-benchmark execution/serialization pilot: PASS.
- F2–F5 formula sets: generated under controlled seed; F5 cardinality matches the paper, historical membership unknown.
- F6 formula set: incomplete due prior 120s and 240s timeouts; source-level cost quantified.
- Full 500-MDP × six-condition × paper-agent parameter-grid reproduction: **NOT RUN**.

### Next gate (v8.96)

1. Extend the pilot to at least one nontrivial paper-core agent on each benchmark, after verifying agent configuration and native counters.
2. Add strict per-run provenance records and resource ceilings (wall time, RSS, process-group timeout, exit status, output integrity).
3. Validate accurate/inaccurate prior pairing on the same sampled test MDPs before any comparative analysis.
4. Only then authorize staged 500-MDP conditions. The script-faithful and corrected-safe modes must remain separately labelled.

## 7. Evidence locations

- Preregistration: `external_evidence/BBRL/native_pilot_v895/PREREGISTRATION_v895.md`
- Summary: `external_evidence/BBRL/native_pilot_v895/PILOT_SUMMARY_v895.json`
- Per-benchmark parser outputs: `external_evidence/BBRL/native_pilot_v895/{GC,GDL,Grid}_PARSED_RESULT.json`
- Raw stdout/stderr, command records, decompressed result data, and binaries: `external_evidence/BBRL/native_pilot_v895/`
- Regression tests: `current/v6.2/tests/test_bayes_rl_bbrl_native_pilot_v895.py`

Historical P0–P11 and Track A remain preserved. Active branch remains `current/v6.2`.
