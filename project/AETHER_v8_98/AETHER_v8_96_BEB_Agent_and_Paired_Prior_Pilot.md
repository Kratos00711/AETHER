# AETHER v8.96 — BEB Native Agent and Paired-Prior Pilot

**Date:** 2026-12-05  
**Parent:** v8.95  
**Active development line:** `current/v6.2`

## 1. Executive result

A native BBRL BEB agent pilot was executed on the same 30 held-out test MDPs per benchmark already serialized in v8.95. BEBAgent used `beta=1.0`, a value included in the paper's checked-in BEB parameter grid. For each benchmark, two offline agent instances were created: one from the accurate prior distribution and one from the inaccurate prior distribution. The two run conditions reused the exact same serialized test experiment and used the same run seed within each benchmark pair.

All six run conditions (GC/GDL/Grid × accurate/inaccurate prior) exited successfully and passed serialized-result integrity checks. All 180 reward trajectories contained exactly 250 rewards. The pilot validates native agent construction, offline prior loading, online execution, common-test-MDP pairing, and result parsing. It is **not** a paper reproduction, statistical confirmation, or a tuned BEB comparison.

Focused regression: **349 passed, 910 deselected**.

## 2. Agent selection and source grounding

The BBRL `agents.lua` configuration registers `BEBAgent` with `--beta` values `{0.25, 0.5, 1, 1.5, 2, 2.5, 3, 4, 8, 16}`. `Agent.cpp` constructs BEBAgent from `--beta`. `BEBAgent::learnOffline_aux` accepts `DirMultiDistribution`, obtains the state/action counts, reward table, and Dirichlet prior counts from the supplied distribution, and rejects unsupported distribution types. This made BEB a compact native paper-core agent for the first post-RandomAgent pilot.

`beta=1.0` was selected as a representative registered value, not as an optimized or best-performing setting.

## 3. Paired-prior design

For each benchmark:

- Test MDPs: the exact v8.95 30-MDP experiment file generated from the accurate benchmark distribution.
- Accurate prior: `GC-distrib.dat`, `GDL-distrib.dat`, or `Grid-distrib.dat`.
- Inaccurate prior: official bundled `UGC-distrib.dat`, `UGDL-distrib.dat`, or `UGrid-distrib.dat`.
- Agent: `BEBAgent`, `beta=1.0`.
- Run seed: identical within the accurate/inaccurate pair for each benchmark (GC 896110, GDL 896120, Grid 896130).
- Horizon: 250; discount: 0.95; one thread; safe simulations true.

The accurate and inaccurate conditions therefore use byte-identical serialized test experiment files and common run seeds within each pair. The offline prior files differ by design. This is a paired test-set sensitivity diagnostic, not a fully preregistered confirmatory experiment. The earlier exploratory v8.96 runs with different seeds are also retained, but v8.96c is the paired-seed result set used for the reported descriptive values.

## 4. Execution and parser gates

Each condition ran native offline learning, agent decompression, native experiment execution, and result decompression. Run commands had a 90-second wall timeout with POSIX process-group termination on timeout. The observed native run wall times were:

| Benchmark | Accurate prior | Inaccurate prior |
|---|---:|---:|
| GC | 0.132 s | 0.150 s |
| GDL | 0.200 s | 0.195 s |
| Grid | 2.810 s | 2.248 s |

All commands exited 0, no command timed out, and all six parsed results satisfied:

- `mdp_count = rList_count = nextMDP = 30`;
- 30 reward vectors, each of length 250;
- discount factor 0.95 and horizon 250;
- serialized `safeSim=true`;
- zero trailing bytes.

Peak RSS was not measured in this pilot; do not interpret the wall-time logs as complete resource accounting. A future scaled run must add explicit RSS measurement and retain the 90-second per-command timeout or a justified, preregistered alternative.

## 5. Descriptive paired-prior outcomes

Discounted returns use the pilot's 250-step horizon and γ=0.95. Values below are means over the same 30 test MDPs in each within-benchmark pair.

| Benchmark | Accurate prior mean | Inaccurate prior mean | Difference (accurate − inaccurate) |
|---|---:|---:|---:|
| GC | 41.4582 | 39.0778 | +2.3804 |
| GDL | 2.8948 | 2.9487 | −0.0539 |
| Grid | 5.9909 | 0.2409 | +5.7499 |

These are descriptive pilot observations only. No hypothesis test, confidence interval, multiplicity correction, parameter tuning, or paper-level claim is made. In particular, the mixed GC/GDL/Grid pattern must not be collapsed into a universal claim that accurate priors always improve BEB.

## 6. What this establishes / does not establish

**Established:** BEBAgent can be created natively from both official accurate and inaccurate DirMultiDistribution priors; all six paired conditions execute on common serialized test MDPs; parser and serialization gates pass.

**Not established:** exact reproduction of the paper's full 500-MDP conditions; statistical significance; optimal beta; reproduction of reported paper means; complete resource ceilings (RSS missing); full comparison against BAMCP/BFS3/SBOSS/OPPS-DS; resolution of F6 formula generation.

## 7. Next gate (v8.97)

1. Add RSS sampling and stronger resource provenance to the runner.
2. Run a low-cost BFS3 or BAMCP paper-core pilot with verified CLI parameters and strict limits.
3. Independently validate accurate/inaccurate prior pairing for that agent on byte-identical test MDP files.
4. Audit whether the BBRL paper's statistical procedure can be reproduced without silently choosing between the ambiguous S3 notation interpretations already recorded.
5. Only after agent-specific pilots and resource gates pass, stage the full 500-MDP condition grid.

## 8. Evidence locations

- Paired-seed summary: `external_evidence/BBRL/native_pilot_v896/V8_96C_PAIRED_SEED_SUMMARY.json`
- Initial exploratory summary: `external_evidence/BBRL/native_pilot_v896/V8_96_PILOT_SUMMARY.json`
- Parsed results: `external_evidence/BBRL/native_pilot_v896/parsed/`
- Native stdout/stderr and exact command records: `external_evidence/BBRL/native_pilot_v896/logs/`
- Runner scripts: `external_evidence/BBRL/native_pilot_v896/run_v896_beb_pilot.py`, `run_v896_common_seed_pairing.py`
- Regression: `current/v6.2/tests/test_bayes_rl_bbrl_native_pilot_v896.py`

Historical P0–P11 and Track A remain preserved. Active development remains `current/v6.2`.
