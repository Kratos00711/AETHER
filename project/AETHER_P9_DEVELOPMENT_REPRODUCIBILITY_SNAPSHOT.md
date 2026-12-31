# P9 development reproducibility snapshot

Captured: 2026-12-06T18:42:12.536015+00:00

**Classification:** development source/environment snapshot only. It is not a Stage 2 environment lock, preregistration, or authorization to execute.

- Active branch: `current/v6.2`; controlling project gate: v9.44.
- Stage 2: OPEN / NOT FROZEN; Stage 3 and confirmatory seed generation remain unauthorized.
- Current runtime: 3.13.6, Windows-11-10.0.26300-SP0, key packages: {'numpy': '2.3.3', 'scipy': '1.18.1', 'scikit-learn': '1.9.1', 'pytest': '9.2.0', 'mpmath': '1.4.1', 'cloudpickle': '3.1.3'}.
- Current `pip freeze` SHA-256: `fabe8aeaddd86551cb923f75f7bf8561c6a9ec2299fecd568e57a2136e210228`.
- The snapshot hashes the v9.28 protocol, active BMPS protocol/reference/runner/RNG code, focused tests, and historical v9.13 Track B protocol, source, manifests, claim register and result summaries. The exact file list and hashes are in the JSON companion.
- The historical Track B execution manifest records Linux/Python 3.13.5; the current environment is Windows and must not be represented as a reproduction of that run.

## Still needed for P9

Resolve the protocol and comparator configuration; define immutable input and seed-manifest identities; lock the final analysis scripts, dependencies/runtime, and resource scope; bind every new output to a run manifest; then obtain independent reproduction. This snapshot does none of those and no experiments were run to create it.
