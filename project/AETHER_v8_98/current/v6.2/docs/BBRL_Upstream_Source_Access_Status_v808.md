# BBRL upstream source-access reconnaissance — v8.08

Date checked: 2026-12-05.

## Public repository metadata observed

Repository: https://github.com/mcastron/BBRL

The public GitHub repository page identifies BBRL as a C++ open-source Bayesian reinforcement-learning benchmark library. The rendered repository page showed a `master` branch, 104 commits, `src/`, `scripts/`, `doc/`, `data/distributions/`, `templates/`, a top-level `CMakeLists.txt`, and a GPL-2.0 license. Its changelog states that version 1.3 added `BFS3Agent`, `SBOSSAgent`, and `BEBAgent`. The v1.4 changelog specifically records a fix where `SBOSSAgent` parsed `--delta` using the `--C` flag instead. This is a high-priority regression target for the native CLI/API audit.

The 2016 benchmark paper describes BBRL as a C++ library, outlines a command-line workflow for generating FDM distributions and experiments, and states that the library includes seven algorithms and three test problems with two prior distributions each.

## Access result and limitations

The repository metadata is visible, but the source checkout was not obtained in this runtime. Opening the repository's `src/` tree through the available web retrieval path failed. A local `git ls-remote https://github.com/mcastron/BBRL.git HEAD` attempt failed before receiving a response because DNS resolution for `github.com` failed. Consequently, no immutable commit SHA, archive SHA-256, source-tree fingerprint, native build, native execution, or C++ API mapping has been produced.

Do not treat the `master` branch name as an immutable source identity. The next native-source step must resolve a full commit SHA, download by that SHA, verify archive and extracted-tree digests, inspect the GPL-2.0 license obligations, and audit the actual source before building or running it.

## Consequences for AETHER

- The v8.05 adapter executes the existing independent Python references only.
- The v8.06 resource layer measures per-call Python wall/CPU time and does not enforce a hard timeout.
- The v8.07 panel performs paired development analysis with Holm adjustment; it is not confirmatory.
- The v8.08 manifest verifies local artifact identity; manifest equality alone does not establish output equivalence.
- No C++ source parity or native execution is claimed.

## References

- BBRL repository: https://github.com/mcastron/BBRL (repository page inspected 2026-12-05).
- Castronovo, Ernst, Couëtoux & Fonteneau (2016), *Benchmarking for Bayesian Reinforcement Learning*, PLOS ONE 11(6), e0157088: https://doi.org/10.1371/journal.pone.0157088.
