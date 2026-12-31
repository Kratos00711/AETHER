# v8.95 Native 30-MDP Pilot — Preregistration

**Registration timestamp:** 2026-12-05 (UTC; before pilot execution)
**Purpose:** Validate multi-benchmark experiment creation, safe-simulation serialization, reward-vector/MDP positional alignment, parser behavior, and basic native run stability before any 500-MDP experiment.

## Fixed design
- Benchmarks: GC, GDL, Grid, using the BBRL 2.0 bundled test-distribution files.
- Sample size: 30 MDPs per benchmark (90 total), one trajectory per MDP.
- Agent: RandomAgent only. This is an execution/parser pilot, not a comparative algorithm evaluation.
- Prior/test distribution: use the matching accurate distribution for each benchmark. RandomAgent does not use a learned model; no inaccurate-prior claim is made.
- Discount: 0.95; horizon: 250; threads: 1; compressed outputs.
- Safe simulation: explicitly enabled at `--new_experiment`, where source consumes and serializes the flag.
- Seeds: experiment generation 895100/895200/895300; online run 895101/895201/895301. Seeds are fixed before execution and are not historical paper seeds.
- No parameter tuning, result-dependent exclusions, or seed changes.

## Acceptance criteria
1. All commands exit 0 and produce decompressed result files.
2. For each benchmark: mdp_count = rList_count = nextMDP = 30.
3. Every reward vector has exactly 250 rewards.
4. gamma=0.95, horizon=250, safeSim=true, trailing_bytes=0.
5. Report returns only as descriptive pilot diagnostics; no significance tests or claims of paper reproduction.

## Stop/interpretation rules
Any failed criterion blocks scaling and is reported as a failure/open issue. Passing criteria authorize a larger preregistered pilot; they do not validate algorithmic performance or the complete paper protocol.
