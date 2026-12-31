# AETHER v8.93 Continuation State

Continue from full workspace checkpoint v8.93. Active branch remains `current/v6.2`; preserve historical/frozen P0–P11 and Track A.

Read first:
- `AETHER_v8_93_BBRL_Source_Archive_Provenance_Closure.md`
- `CURRENT_STATUS_v8_93.md`

The uploaded `external_evidence/BBRL/BBRL-master.zip` has ZIP comment `5bc9913f022973dee8b5890fbae15edb900fdb0f`, matching the public GitHub commit page. This closes archive-to-commit metadata linkage. Do not overstate it as a signed release/tag attestation; that remains open. The uploaded tree is consistent with the README's 2.0 changelog feature families.

Next priority: design and execute a protocol-matched native BBRL pilot. Recover exact paper settings for benchmark distributions, accurate/inaccurate priors, agent parameters, offline/online budgets, horizon/discount, seeds, number of sampled MDPs, timing phases, and reported metrics. Use source docs, main article, S1-S3, and original BBRL CLI manuals. Keep each setting source-cited. Record exact commands, compiler/toolchain, build flags, stdout/stderr, raw per-MDP outputs, hashes, and deviations. Do not compare to paper tables until the protocol is sufficiently matched. Do not claim empirical reproduction from compilation or smoke tests.

Focused test command: `python -m pytest -q tests -k 'bbrl or fdm'`; v8.93 result: 335 passed, 910 deselected.
