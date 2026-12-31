<p align="center"><img src="assets/aether-banner.svg" alt="AETHER — computation, information and action in Bayesian decision systems" width="100%"></p>

<p align="center"><b>A research workspace for understanding where a decision loses value — and where limited resources might help.</b></p>

<p align="center">
<a href="paper/AETHER_author_manuscript.pdf">Paper</a> · <a href="#the-idea">The idea</a> · <a href="#architecture">Architecture</a> · <a href="#research-evidence">Evidence</a> · <a href="#explore-the-project">Code</a> · <a href="#get-the-complete-project">Complete archive</a> · <a href="docs/history.md">History</a>
</p>

---

## The idea

An agent can make a poor decision because it **does not know enough about its world**, or because it **has not computed a sufficiently good decision from what it already knows**. AETHER studies that distinction through Bayesian decision models, computation stopping, information gathering and shared resource allocation.

**AETHER** began as *Adaptive Evaluation of Thinking, Exploration and Resource Allocation for Multi-Agent Decision-Making*. Its research developed into several distinct studies, implementations and audits. This repository preserves the complete supplied workspace and explains how those pieces fit together.

| THINK | PROBE | ACT |
|:---|:---|:---|
| Run an additional computation. | Acquire an external observation. | Execute the current decision. |
| Can more reasoning reduce decision loss? | Would better information change the decision? | Is the expected gain worth the remaining cost? |

> **Scope:** THINK–PROBE–ACT is the conceptual framework. Implemented prototypes and bounded candidates have different capabilities; the repository does not present them as one universally validated controller.

**[Read the author-provided final manuscript (PDF) →](paper/AETHER_author_manuscript.pdf)**  
*Allocating Computation and Information in Bayesian Decision Systems: Evidence from AETHER's Multi-Agent, Synthetic-Benchmark, and BMPS Studies.* This is the provided author copy; a proceedings publication or DOI is not asserted.

**Presentation:** [10-minute oral deck](presentations/AETHER_10_Minute_Oral_Presentation.pdf) · [Extended deck with technical backup slides](presentations/AETHER_Extended_Oral_Presentation.pdf)

## Architecture

![Architecture](assets/architecture.svg)

<details>
<summary>Editable Mermaid diagram source</summary>

```text
flowchart LR
    W[World / opponent] -->|observable history| B[Bayesian belief]
    B --> E[Decision-value estimates]
    E --> R{Resource decision}
    R -->|THINK| C[Search / simulation]
    C --> E
    R -->|PROBE| I[Information action]
    I --> W
    R -->|ACT| A[External action]
    A --> W
    S[Shared budget and deadlines] -. constraints .-> R
    L[RNG lineage, source hashes and resource records] -. audit .-> C
    L -. audit .-> I
    L -. audit .-> A
    classDef core fill:#103f52,stroke:#38c8b3,color:#fff
    classDef neutral fill:#edf5f8,stroke:#84a6b7,color:#17394a
    class B,E,R core
    class W,C,I,A,S,L neutral
```

</details>

The mathematical accounting uses three values for the **same** decision problem:

$$\mathrm{EVPI}=V_{\mathrm{PI}}-V_{\mathrm{BA}},\qquad R_{\mathrm{comp}}=V_{\mathrm{BA}}-V_{\mathrm{candidate}}$$

$$R_{\mathrm{total}}=\mathrm{EVPI}+R_{\mathrm{comp}}.$$

Here the perfect-information, Bayes-adaptive and implemented-policy values must use compatible horizons, actions, rewards and information constraints. The identity alone does not prove estimator accuracy, an optimal controller, or superiority over other methods. [Architecture and implementation map →](docs/architecture.md)

## Research evidence

The archive contains **separate evidence streams**, with different tasks and estimands.

![Research evidence map](assets/evidence-map.svg)

<details>
<summary>Editable Mermaid diagram source</summary>

```text
flowchart TB
    P[AETHER research programme] --> TA[Track A: registered multi-agent study]
    P --> TB[Track B: complementary-diagnostic benchmark]
    P --> DV[Later comparator and reproducibility development]
    TA --> NA[Five registered primary gates not met]
    TB --> PC[Task-specific positive-control effects]
    TB --> AU[Corrected evaluator and pair-aware baseline audits]
    DV --> BM[Local BMPS and bounded depth-2 studies]
    DV --> BR[VOC / Bayesian RL implementations and native pilots]
    DV --> RP[Resources, seed lineage and execution controls]
```

</details>

| Stream | Main record | Interpretation |
|---|---|---|
| **Track A** | H1–H5 did not meet their registered primary acceptance criteria. | Negative findings remain part of the research record. |
| **Frozen Track B v4** | Reported reward, stopping and allocation effects in a constructed synthetic task. | Positive-control mechanism evidence, with later evaluator-audit qualifications. |
| **Corrected internal reproduction** | Public-information boundaries and stronger baselines were audited separately. | Distinct from both the frozen v4 results and external independent reproduction. |
| **Historical v9.17 comparison** | 206-root adaptive vs pair-aware fixed contrast: +0.032286; archived 95% CI [0.025796, 0.038888]. | Specific synthetic-task result; not a BMPS comparison. |
| **BMPS development** | 896 paired pilot worlds; all four adjusted arm-count intervals included zero. | Exploratory; no general superiority established. |
| **VOC / BBRL** | Restricted implementations, audits and development/native pilots. | The referenced saved panels contain no AETHER head-to-head arm. |

[Study definitions, results and limitations →](docs/experiments.md)

## Explore the project

The archive is published as a **browseable folder tree**, not only as a ZIP download.

```text
aether-research/
├── README.md                        # Research overview
├── assets/                          # Original repository visuals
├── paper/                           # Author-provided final manuscript copy
├── presentations/                   # Main and extended oral-presentation PDFs
├── docs/                            # Architecture, evidence, history and usage
├── tools/                           # Read-only verification and restoration helpers
├── archive/
│   ├── FILE_MAP.json                # Every original archive member and SHA-256
│   ├── RELEASE_PARTS.json           # Complete-archive download manifest
│   └── chunks/                      # Exact segments of oversized snapshot files
└── project/                         # Complete supplied archive, extracted for browsing
    ├── AETHER_v8_98/
    │   ├── current/v6.2/            # Active research/development branch
    │   │   ├── src/aether_v6/       # Algorithms and infrastructure
    │   │   ├── tests/               # Preserved tests
    │   │   ├── experiments/         # Historical experiment entrypoints
    │   │   ├── publication/         # Studies, audits, manuscripts and pilots
    │   │   └── docs/                # Original development documentation
    │   ├── historical/             # Original programme, Track A and Track B
    │   ├── external_evidence/      # Comparator/source/native evidence
    │   └── source_archives/        # Earlier supplied releases
    └── AETHER_RECURSIVE_ARCHIVE_EXPANSION/
```

### Start here

| If you want to… | Open |
|---|---|
| Read active algorithm implementations | [Active source](project/AETHER_v8_98/current/v6.2/src/aether_v6) |
| Understand the original repeated-game / Arena-N programme | [Original programme](project/AETHER_v8_98/historical/main_P0-P11_TrackA) |
| Inspect frozen Track B v4 | [Frozen source and execution evidence](project/AETHER_v8_98/historical/TrackB_release_v4) |
| Read the latest integrated evidence synthesis | [Research-package addendum](project/AETHER_v8_98/current/v6.2/publication/ICMICS_2027_RESEARCH_PACKAGE_ADDENDUM_20261207.md) |
| Check actual framework implementation boundaries | [Claim-to-code review](project/AETHER_FRAMEWORK_EVIDENCE_REVIEW.md) |
| Check the preserved scientific prerequisites | [Stage 2 dossier](project/AETHER_STAGE2_GATE_CLOSURE_DOSSIER.md) |
| Locate every original file | [Complete file map](archive/FILE_MAP.json) |

Embedded historical `.git` directories appear as `_git_history` so they can be stored as archival data inside a new repository. Files over 40 MiB are represented by an explicit `.ARCHIVE_POINTER.json` and exact binary chunks. **All 11,270 original members are accounted for.** Restoration helpers reverse those storage adaptations; scientific source contents are preserved.

## Get the complete project

### Browse or clone

```bash
git clone --config core.longpaths=true https://github.com/Kratos00711/aether-research.git
cd aether-research
python tools/verify_snapshot.py
```

This is a large archival repository: the snapshot intentionally retains earlier archives, native binaries and historical evidence. Verification checks every mapped original member, including chunked files, without running research code.

On Windows, use the clone command above: `--config core.longpaths=true` persists long-path support for this repository before checkout. The preserved nested archives contain deep paths. For an existing clone, run `git config core.longpaths true` inside it before checking status or restoring files. Prefer a short destination such as `C:/research/aether-research`. See [Windows checkout details](docs/archive.md#windows-checkout).

### Download all archive parts

**[Open the complete-archive release →](https://github.com/Kratos00711/aether-research/releases/tag/archive-2026-12-07)**

Download all `AETHER_COMPLETE_ARCHIVE_PART_*.zip` assets and `RELEASE_PARTS.json` into one directory. Each part is an independently openable ZIP containing a segment of the **original** archive. The parts must be combined; they are not individual project releases.

Or download and verify all parts automatically:

```bash
python tools/download_archive_parts.py --output-dir downloaded-archive
```

```bash
python tools/restore_complete_archive.py --parts-dir /path/to/downloads --output-dir /path/to/restored
```

The helper verifies each asset and segment, reconstructs the byte-exact original ZIP, and checks its SHA-256. Optional `--extract` restores the full original folder tree after verification. **Use a new empty destination.**

The publication helpers require **Python 3.11 or newer** and use only its standard library.

| Archive identity | Value |
|---|---|
| Original filename | `AETHER_COMPLETE_RESEARCH_WITH_LATEST_WORK_20261207.zip` |
| Exact size | 773,419,998 bytes |
| Members | 11,270 |
| SHA-256 | `55144137216f03688def2a826aa4c62857d4497e210fb2bbee58caba3b17bf10` |
| Formal controlling checkpoint | v9.44, with later additive artifacts |
| Active development path | `AETHER_v8_98/current/v6.2` |

[Storage, restoration and integrity details →](docs/archive.md)

## Reproducibility and status

The stored December 7 workspace remains **Stage 2 open / not frozen** for the prospective comparator programme. Later resource labels such as v9.53 are artifact identities, not a new fully validated framework release.

Historical test runs belong to their own snapshots and environments. The final archived broad Windows runs retain 23 failures; component passes are not presented as a clean current full-suite result. No new confirmatory experiments were run to publish this repository. [Reproducibility guide →](docs/reproducibility.md)

## Research history

![Project history](assets/history.svg)

<details>
<summary>Editable Mermaid diagram source</summary>

```text
flowchart LR
    U[Adaptive boss AI / Unity] --> T[TRIAGE: Python research pivot]
    T --> A[AETHER P0–P11 / Track A]
    A --> B[Track B redesign and synthetic studies]
    B --> V[v6–v9 comparator and audit cycle]
    V --> F[December 7 complete archive]
    F --> G[Public research repository]
```

</details>

[Detailed development timeline →](docs/history.md)

## Development workflow

The stable public project is on `main`; `develop` integrates implementation work, `docs/research-guide` supports documentation updates, and `release/archive-2026-12-07` preserves the original archive release. Changes use pull requests and archive-integrity checks. These branches do not change the archived scientific gates.

![Branch workflow](assets/branch-workflow.svg)

[Branch guide](docs/workflow.md) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md) · [CI runs](https://github.com/Kratos00711/aether-research/actions)

## Author, citation and rights

**Anmol Sharma** · School of Computer Science and Engineering, VIT-AP University.

Use [CITATION.cff](CITATION.cff) and name the exact study/version you use. Repository publication is not a claim of a proceedings publication or DOI.

The snapshot includes third-party research/code evidence with its own notices. Public access does not apply a new blanket license to every included file. [Rights and third-party materials →](docs/third-party.md)

---

<p align="center"><b>Computation, information, and action — evaluated with explicit evidence boundaries.</b></p>
