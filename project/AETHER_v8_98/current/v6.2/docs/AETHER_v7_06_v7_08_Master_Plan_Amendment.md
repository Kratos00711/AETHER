# AETHER v7.06–v7.08 Master Plan Amendment — Spawn-Safe Comparator Isolation

Date: 2026-12-04  
Active branch: `current/v6.2`

This amendment adds a spawn-safe, import-path-based isolated execution option for comparator adapters. The worker resolves module-level functions and receives picklable arguments, preserving the adapter's output and native counters while attaching sampled process-tree resource measurements and provenance validation. Seven existing adapter families are registered.

**Evidence boundary:** direct-vs-spawn parity was tested only for Bayesian bandit and Exact DP. VOC, BMPS, BAMCP, UCT and DQN remain registered but not individually parity-verified. DQN GPU/device semantics remain unverified. The prior full-suite timeout remains unresolved. This amendment does not alter the scientific method, hypotheses, preregistration, gate criteria or gate states.

See `docs/review/AETHER_v7_06_v7_08_Spawn_Safe_Family_Isolation_Audit.md` and `CURRENT_STATUS_v7_08.md`.
