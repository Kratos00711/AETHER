# AETHER v6.72 — Native-Unit-Enforced Resource Parity Contract

Date: 2026-12-03  
Base: v6.71 audit-only increment  
Status: implementation and targeted synthetic validation complete.

## 1. Contract changes

`ResourceRecord` now carries an optional paired `native_work_unit` and `native_work_count`. The pair must be supplied together, labels must be non-empty, and counts must be non-negative integers. For the known v6.70 adapters, the contract enforces method identity and counter consistency:

| Adapter method | Required native unit | Count source |
|---|---|---|
| `voc_static`, `voc_dynamic` | `voc_leaf_computations` | `inference_actions` / returned computation count |
| `bamcp_root_sampled_uct` | `bamcp_root_simulations` | `search_simulations` |
| `finite_horizon_uct` | `finite_horizon_uct_simulations` | `search_simulations` |

The resource report preserves each method's native unit and count separately.

## 2. Comparison modes

- **equal_wallclock:** requires a shared end-to-end wall-clock cap. Heterogeneous native units are allowed because the comparison is based on common elapsed/resource dimensions. Native counters are reported but not scalarized. Caller-required native counter fields are rejected across heterogeneous units.
- **equal_simulation:** requires a shared `native_work_count` cap and one identical, declared native-work-unit label across all methods.
- **joint_cap:** requires both shared wall-clock and native-work caps, plus one identical native-work-unit label across all methods.

The shared cap is an upper bound, not a claim that each method consumed exactly the same amount. Eligibility remains a contract check, not evidence of scientific equivalence, canonical fidelity, or confirmatory status.

## 3. Adversarial regression

The v6.71 false-eligibility construction is now rejected. A VOC record cannot be relabelled as a BAMCP or UCT simulation record. Equal-wall-clock panels with VOC/BAMCP/UCT can remain eligible when common resource measurements are complete, while their native units remain distinct. Equal-simulation panels with heterogeneous units are rejected.

## 4. Validation

Focused resource-contract and adapter regression group: 41 passed. This includes v6.64 resource-accounting tests, v6.68 instrumentation tests, v6.69 isolated/tuning instrumentation tests, and v6.70 native-workload tests. Full integrated suite was not run and remains NOT VERIFIED.

No benchmark-scale experiments, DQN 5M-step training, h=25 DP sweep, new seeds, confirmatory runs, or gate promotions were performed.

## 5. Remaining limitations

- GPU sampling remains optional and environment-dependent; unavailable measurements remain null.
- Process-tree RSS is sampled, not an OS-exact high-water mark.
- Equal-wallclock is the appropriate common budget panel for heterogeneous native-work units; it does not by itself equalize tuning, information, or simulation quality.
- Exact canonical baseline fidelity and independent resource parity remain open.

## 6. Gate state

G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.
