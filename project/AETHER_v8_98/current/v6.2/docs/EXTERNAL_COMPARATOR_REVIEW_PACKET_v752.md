# External Comparator Review Packet — v7.52

**Status: NOT REVIEWED.** This packet is prepared for a genuinely independent reviewer. No reviewer, affiliation, signature, or findings are asserted.

## Purpose

Request independent scrutiny of comparator source fidelity, tiny-instance reference correctness, BAMCP Bayes-adaptive search semantics, local native-work calibration, and matched-budget contracts.

## Included source identity

The machine-readable packet `diagnostics/EXTERNAL_COMPARATOR_REVIEW_PACKET_v752.json` lists every source artifact, byte count, and SHA-256 digest. Reviewers should verify those digests before review and record any changed files.

## Review questions

1. Are KG, IDS/V-IDS, BMPS, Dynamic VOC, and BAMCP faithful to their canonical methods within the exact restricted domains claimed?
2. Are the toy reference implementations mathematically independent and correct?
3. Does BAMCP preserve a single sampled static latent model throughout each simulation and correctly update Bayesian histories?
4. Are rollout, exploration, terminal, and action semantics adequately disclosed?
5. Are native counters and timing measurements valid for the stated microbenchmarks?
6. Are the small-sample bootstrap intervals interpreted conservatively?
7. Do matched comparison contracts enforce equal objectives, protocols, workloads, and relevant hardware constraints?
8. What should remain ineligible for confirmatory comparison?

## Reviewer declaration required

The reviewer should provide an identifiable reviewer name or persistent ID, affiliation, date, conflict/independence statement, detailed findings, and verifiable attestation. Until those fields are completed and independently checked, external review remains outstanding.

## Boundaries

Packet preparation is not review. Source hashes establish artifact identity, not correctness. No confirmatory runs, seeds, or gate promotions are authorized by this packet.
