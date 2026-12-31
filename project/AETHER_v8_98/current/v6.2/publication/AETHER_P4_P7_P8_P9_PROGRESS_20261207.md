# P4/P7/P8/P9 continuation evidence (2026-12-07)

This update adds development evidence and narrows the unresolved work. It does not authorize confirmatory runs, freeze Stage 2, or authorize Stage 3.

## P4 — Track B fixed-prior semantics

Expanded the synthetic exact reconciliation test over all 16 public screen patterns and budgets 4–12 (288 allocator checks). The frozen v4 fixed-prior baseline chooses complete two-query project pairs ranked by known stake with stable project-ID tie-breaking; its choice depends only on `PublicAllocationState`, not latent quality. Existing v9.14 formula crosswalk checks continue to match the frozen v4 allocation/return and screen-stopping formulas. Focused validation across the Track B reconciliation and BMPS analysis guards: **8 passed**, one pre-existing pytest/AnyIO deprecation warning.

P4 remains open for the mismatch between v9.14 best-fixed-budget stopping and registered H2 fixed-three-query stopping, plus unresolved F914 lineage under P7. No independent review occurred; the owner’s P10 waiver remains explicit.

## P7 — Runtime/launcher census

Refreshed the static AST audit after the latest additions: 319 Python files scanned, 38 under `experiments/`, 17 experiment files with RNG generator APIs, zero parse errors, and zero direct-launch calls identified. The scanner flags 35 seed-bearing `__main__` entrypoint candidates without manifest/preflight signals. These are static review candidates, not proven executable bypasses; dynamic imports, shell/PowerShell launchers, generated commands, notebooks, reflection, runtime reachability, historical ownership, and complete derived-stream collisions remain unproved.

The two successful reduced-lifecycle root integers had zero exact-literal overlap against the current static inventory; that narrow result is not a derived-lineage proof. The cross-host registry still has only a documented deployment contract and same-database SQLite behavior, not a deployed distributed consistency service. P7 remains open.

## P8 — Full-lifecycle development resource probe

Added an isolated, outcome-blind probe of the real BMPS budget protocol at eight reduced-budget jobs across four corner cells (two repetitions each). Every successful job included GP/BO training, shortlist validation, and test phase measurement. Budgets were 3×20 training episodes, two candidates ×20 validation episodes, and 20 test episodes; horizon 8 and MC=128. Median internal phase times were 0.0375 s training, 0.0268 s validation, 0.0139 s test, and 0.0250 s BO/orchestration. Median spawn-isolated wall time was 2.0422 s, CPU 1.9219 s, and RSS 150.9 MiB. Four GP fits warned that a length-scale reached its lower bound. No reward output was retained.

The first attempt failed because legacy `root_seed + iteration` exceeded sklearn’s uint32 `random_state` range; the failure is preserved and the later development-only run used in-range fixed roots. The profile is too small and narrow to extrapolate to canonical budgets or compare to depth-2 resource/quality curves. Depth-2 has no analogous tuning lifecycle. P8 remains open until canonical lifecycle parity, prospective caps, adequate repetitions/platform scope, and failures/missingness policy are established.

## P9 — Unified development bundle

Created `publication/development_bundles/p9_development_readiness_20261207/` with 25 source/result hashes, a 165-line local `pip freeze` inventory, platform/Python metadata, and bundle-content digest `2c739b84768197556c378c158cfeda5911711734cec4181a683969eb87443cbe`. It binds the protocol, analysis CLI/tests, fixed-prior source reconciliation, launcher audit, resource/oracle evidence, and the preserved failure receipt.

This is a development-readiness bundle, not a dependency lock or confirmatory run bundle: it lacks confirmatory inputs/seed manifest and run receipt; the local package inventory does not reconstruct OS/native libraries or the historical Linux environment; P7/P8 are open. P9 remains partial/open.

## Current gate disposition

P4 has internally validated baseline semantics but retains estimand/lineage questions. P7/P8/P9 remain open. P10 remains an owner waiver rather than independent review; P11 remains conditional. Stage 2 is OPEN / NOT FROZEN, confirmatory seed generation is unauthorized, and Stage 3 is unauthorized. No confirmatory seed or experiment was created.


### Additional launcher-format inventory

A static scan covered 145 non-Python/configuration files under current/v6.2: 12 shell scripts, 115 YAML files, 6 YML files and 12 TOML files; no PowerShell, batch/CMD, or notebook files were found. Ten lines matched a narrow launch-command pattern; they were test commands or the intentionally unexecuted supplemental v9.14 reproduce script. No non-Python launcher was executed. See `diagnostics/nonpython_launcher_census_v952.json`. This narrows file-format coverage but cannot exclude external schedulers, dynamic command construction or actual runtime reachability.
