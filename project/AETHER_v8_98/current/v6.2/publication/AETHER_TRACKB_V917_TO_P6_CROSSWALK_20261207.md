# Track B v9.17 evidence crosswalk to Stage 2 P6 (2026-12-07)

## Finding

The active archive already contains a blinded variance-only pilot and a completed internal confirmatory Track B pair-aware comparison under the frozen v9.17 protocol. This evidence postdates the generic v9.28 statement that Track B N was blocked, so the v9.28 text is superseded for this exact protocol after crosswalk. Do not rerun or reuse its confirmatory roots. Preserve it as historical/frozen evidence. This closes the **P6 sample-size/power requirement for the v9.17 Track B H2 pair-aware panel only**; it does not close Stage 2 overall.

## Protocol correspondence

Both v9.17 and v9.28 specify the four-project shared-query Track B task and compare adaptive allocation to a pair-aware fixed-prior allocator using fresh independent roots and evaluator expected terminal parity reward. The fixed comparator chooses the three highest prior stake-weighted projects; both policies complete the same three projects and six diagnostics, making query cost equal within each pair. The registered independent unit is one root. v9.17 fixes `delta=0.01`, two-sided alpha .05, 80% target power, and N=206 after its blinded variance pilot.

This crosswalk applies to the v9.17/H2 pair-aware contrast only. It does not turn v9.14's post-hoc best-fixed-budget stopping contrast into the frozen H2 estimand, and it does not provide BMPS power, resource parity, complete seed disjointness for every representation, or external replication.

## Evidence reproduced from saved records (no rerun)

- Blinded pilot: n=100; paired SD 0.050911773104; delta .01; two-sided alpha .05; 80% power; N=206. Pilot roots excluded from the confirmatory manifest.
- Confirmatory sample: 206 roots, fixed/hash-bound seed manifest, protocol SHA-256 `964ac3e236fc7414d1c7c63f956b2dfac21df37e5f6a502c81ab683621551278`.
- Saved primary contrast: adaptive minus pair-aware fixed prior = 0.032285968562182146; 95% paired bootstrap interval `[0.02579562817845584, 0.038887632917244556]`; two-sided p-value `2.22e-18`.
- The archived independent verification is a separate computational recomputation contained in the project archive, not an unaffiliated external review.
- The seed-disjointness audit covered the documented parent-archive JSON integer fields and pilot roots. It is not a proof over every possible transformed/non-JSON historical representation.

## Source hashes

- `PROTOCOL.md` — `964ac3e236fc7414d1c7c63f956b2dfac21df37e5f6a502c81ab683621551278`
- `BLINDED_PILOT.json` — `fab17962202f02935e582056a43f4767cd675a7815fc05ac993604893b593ac8`
- `CONFIRMATORY_SEED_MANIFEST.json` — `def6c4a531f787127756c4436e221cb48f7bd00621d6cec9383480ff355aee59`
- `CONFIRMATORY_RAW_AND_ANALYSIS.json` — `d9286a59811013dc051eb0f0199207ef49f77cd76e5fce7dde7c7e17ff6d4de0`
- `INDEPENDENT_VERIFICATION.json` — `a063cffb98e1a1be881a4522b94974f32c2f75ef8c14ba4172f1aca80b1d55ec`
- `REPORT.md` — `25078e554caa87cd10c7d3adedb2a48ea2ebf48dad2033ab7c8bc6d28a8e2dbe`
- `SHA256SUMS.json` — `1595bd049133a9c7ff39aa0fb9c35409543ca600f888ce4deb78dae5d63a3737`

## Gate disposition

Update P6 to `CLOSED_FOR_V9_17_TRACKB_PAIR_AWARE_INTERNAL_COMPARISON`, scoped exactly as above. Keep P6/P5-related power open for any materially changed estimand or added panel. Keep Stage 2 open because other gates remain open. No new seeds or experiments were generated for this crosswalk.
