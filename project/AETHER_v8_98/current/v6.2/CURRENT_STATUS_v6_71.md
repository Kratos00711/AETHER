# AETHER v6.71 — Current status

Status: adversarial resource-contract audit complete; implementation correction deferred to v6.72.

Key finding: synthetic cross-method preflight can falsely accept VOC as having `search_simulations` if the caller supplies that field. The current contract checks measurement presence but not semantic identity of method-native counters.

No source code or historical evidence was changed in this audit-only increment. No experiments, tuning, confirmatory seeds, or gate promotions. Full integrated suite not run / not verified.
