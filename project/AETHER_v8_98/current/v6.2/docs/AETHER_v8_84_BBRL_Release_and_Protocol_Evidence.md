# AETHER v8.84 — BBRL release identity and paper-protocol evidence audit

Date: 2026-12-05  
Active branch: `current/v6.2`  
Parent: v8.83

## What was established from public source pages

- The BBRL GitHub releases page exposes a `2.0` release and displays the abbreviated commit identifier `5bc9913`. This is a release/tag identity clue, not a full immutable object ID.
- The same release page reports two assets, but the asset payloads were not retrieved.
- The repository changelog records in v1.4 that `SBOSSAgent` had parsed `--delta` using the `--C` flag instead. This confirms the historical bug report, not the correctness of the 2.0 source implementation.
- The BBRL paper identifies S2 as “MDP distributions in detail” and S3 as “Paired sampled Z-test.” The article's published protocol samples N MDPs and samples one trajectory per sampled MDP; the command example uses `--n_simulations_per_mdp 1`. It separately characterises offline and online computation time and states that no explicit computation budget is given to agents.

## Retrieval outcome

A runtime HTTPS attempt to the GitHub source archive and the PLOS S2/S3 DOI endpoints failed before receiving source bytes because runtime DNS resolution was unavailable. Web navigation exposed the public release page and article text, but direct source-tree and supplementary-file endpoints were inaccessible. No repeated retries were made after the same endpoint failure.

## Strictly unverified

- Full commit object ID and immutable archive digest
- BBRL 2.0 C++ source tree and SBOSS parser implementation
- Whether the parser bug is fixed in the exact 2.0 source
- CMake dependency graph and exact GPL-2.0 license bytes
- S2/S3 PDF contents
- Native build, native CLI parser behavior, and Python/native parity

## Protocol boundary that must remain explicit

The paper's retrospective BBRL evaluation is not an AETHER prospective matched-computation-budget protocol. BBRL's published procedure uses one trajectory per sampled MDP and analyses computation time a posteriori; it does not provide an explicit computation budget to the agents. Do not conflate those designs.

## Next action

The next source-conformance step requires actual BBRL 2.0 source bytes (or a complete git bundle with full object ID) and the S2/S3 PDFs. Once supplied/retrieved, hash them, inspect the parser/CMake/license, and only then attempt an isolated native build and sentinel parser test.

No confirmatory N=500 experiments, tuning campaigns, gate promotions, or paper drafting were performed.
