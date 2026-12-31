# Architecture and implementation map

![Architecture](../assets/architecture.svg)

## The decision problem

AETHER separates uncertainty about a latent world from the decision loss of a finite-computation planner. Its prototypes investigate internal computation, external information actions, stopping and allocation across multiple tasks.

The identity `R_total = EVPI + R_comp` is meaningful when every value refers to the same reward, horizon, action space, observation model and compatible policy class. Independent planner randomness must not reveal the true latent environment. Approximate references require explicit error bounds.

## The code families

| Layer | Key implementation files | Responsibility |
|---|---|---|
| Accounting | `decomposition.py`, `estimators.py`, `g2_intervals.py` | Same-problem regret components, estimation and bounded interval checks |
| Meta-actions | `policy.py`, `allocator.py` | Supplied component-specific marginal values and greedy absolute R_comp budget allocation |
| Bayesian tasks | `arena.py`, `arena_chain.py` | Persistent Beta-Bernoulli beliefs, probing, investment and delayed commitment |
| Planning | `bamcp.py`, `bamcp_chain.py`, `uct_mcts.py` | Posterior-root-sampled or explicit-MDP search |
| Metareasoning | `bmps.py`, `bmps_protocol.py`, `voc.py` | Local BMPS, training/selection workflow and restricted VOC models |
| Bounded candidate | `bmps_bounded_lookahead_v926.py` | Depth-limited Bellman computation with a posterior-mean terminal boundary |
| Bandit baselines | `bandit_baselines.py`, `ids_quadrature.py`, `gaussian_kg_policy_v760.py` | IDS, V-IDS, KG and mathematical references in compatible domains |
| Resources | `comparator_pipeline_v680.py`, `pipeline_assembly_v678.py`, `resource_sampling_v670.py` | Lifecycle events, native counters and sampled process resources |
| Isolation | `isolated_family_runner_v706.py`, `isolated_lifecycle_v700.py` | Fresh-process workers and output/provenance checks |
| RNG | `rng_manifest_service_v942.py`, `rng_manifest_bindings_v944.py`, `rng_handoff_registry_v944.py` | Role-scoped declared roots, lineage and finite-width handoff uniqueness |

All filenames above are under [active source](../project/AETHER_v8_98/current/v6.2/src/aether_v6).

## Important implementation distinctions

- Original T1 uses three context rows and three categorical responses. Original Arena-N uses six context rows and five responses; their PROBE implementations are separate.
- The original THINK router used CRR-discounted batch value. Later active shared allocation uses absolute marginal computational-regret reductions, not a validated general CRR controller.
- The v9.19 BMPS adapter is a one-step expected-EVPI-reduction heuristic. It is different from the later bounded depth-2 Bellman policy.
- The bounded policy and exact metalevel DP are different computational methods. Finite-grid agreement does not establish unrestricted horizon-25 optimality.
- Bayesian RL, metalevel selection and online bandit policies have different objectives. Their adapters do not make them automatically comparable.

## Evaluation and information boundaries

<details>
<summary>Editable Mermaid diagram source</summary>

```text
flowchart TB
    M[Declared manifest] --> W[Latent-world stream]
    M --> O[Shared potential outcomes]
    M --> P1[Policy A randomness]
    M --> P2[Policy B randomness]
    W --> EV[Evaluator only]
    O --> H[Public observations]
    H --> A[Policy A]
    H --> B[Policy B]
    P1 --> A
    P2 --> B
    A --> EV
    B --> EV
    EV --> D[Paired per-world outcomes]
```

</details>

Policies receive declared public observations. Latent truth can be used by a separate evaluator, not as undeclared decision information. The history contains material corrections to this boundary; preserve those audits when interpreting old results.

## Resource lifecycle

<details>
<summary>Editable Mermaid diagram source</summary>

```text
flowchart LR
    S[Setup] --> T[Training / tuning]
    T --> V[Selection / validation]
    V --> E[Held-out execution]
    E --> C[Scoring]
    C --> L[Logging / checkpoint I/O]
```

</details>

Not every adapter covers this entire lifecycle: some measure a search call or solver call only. Native units remain distinct; CPU/RSS/GPU measurements must retain their methods and scope.
