# AETHER publication submission-readiness checklist

**Status:** technical work and manuscript drafting complete; human/institutional/venue actions pending.  
**Do not mark this project as submitted or publication-ready until the pending owner actions below are completed.**

## Completed in this workflow

- [x] Clean-room verification of the frozen Track B v4 package (45/45 hash-bound inputs match).
- [x] Frozen package's 16 tests pass.
- [x] Confirmatory protocol executed using registered primary roots only.
- [x] 356 primary roots consumed once; 39 reserve roots unused; no retired roots.
- [x] Confirmatory statistical analysis and Holm correction for H2/H3/H4.
- [x] Post-run manifest/ledger/hash audit passes.
- [x] Exploratory screen-sensitivity, fixed-prior comparison, weight ablation and stopping-cost sensitivity analyses completed and labelled exploratory.
- [x] Invalid v2 paired-ablation output explicitly quarantined and excluded.
- [x] Seven figures generated.
- [x] Track B v4 manuscript draft prepared.
- [x] Track A v3 manuscript preserved as a separate paper candidate.
- [x] Integrated project synthesis and release manifest prepared.

## Required author / institution actions

| Item | Owner | Status | Evidence required |
|---|---|---|---|
| Independent expert review of formal decomposition assumptions | PI / domain expert | Pending | Written review and resolution log |
| Independent expert review of parity testbed and allocation baseline fairness | PI / domain expert | Pending | Written review; explicit treatment of equal-share indivisibility |
| Independent reproduction of v4 confirmatory analysis | Independent reviewer | Pending | Reproduction logs and hash comparison |
| Confirm author list and order | Authors / PI | Pending | Written author approval |
| Confirm affiliations and corresponding author | Authors / PI | Pending | Final manuscript metadata |
| Confirm contribution statements | Authors | Pending | CRediT or venue-required statement |
| Funding and grant statements | PI / institution | Pending | Approved statement or “no external funding” confirmation |
| Conflicts-of-interest statements | Each author | Pending | Individual declarations |
| AI-use disclosure | Authors / PI | Pending | Venue-compliant statement and policy confirmation |
| Institutional AI policy check | Institution / PI | Pending | Written approval or policy confirmation |
| IP ownership and software/data release permission | Institution / IP office | Pending | Release authorization |
| Ethics determination | PI / institution | Pending | Institutional confirmation, even though reported data are synthetic |
| Select target journal or conference | Authors / PI | Pending | Venue name and current author instructions |
| Apply venue template, word/page limit, anonymization | Authors | Pending | Formatted manuscript |
| Recheck references in final citation style | Authors | Pending | Reference audit |
| Final coauthor approval | All authors | Pending | Approval of exact submitted files |
| Submission | Corresponding author | Not started | Submission receipt |

## Required claim checks before submission

- Track A five failed primary hypotheses remain visibly reported; E6 is a bounded synthetic positive result only.
- Track B v1–v3 failures remain historical and are not pooled with v4.
- Track B v4 G4 is described as a restricted comparator pass; BMPS, dynamic VOC, canonical IDS and independent BAMCP remain excluded.
- G3 is an oracle headroom diagnostic, not a deployable allocator result.
- H3's primary comparison is against the registered round-robin equal split; the stronger fixed-prior comparison is exploratory.
- H4 is not described as an independent replication because it shares H3's outcome estimand.
- H2's high-cost failure and lack of pre-screen skip are disclosed.
- The positive-weight score plateau is disclosed; w=0.5 is not called uniquely optimal.
- All practical/real-world generalization and state-of-the-art claims are avoided.
