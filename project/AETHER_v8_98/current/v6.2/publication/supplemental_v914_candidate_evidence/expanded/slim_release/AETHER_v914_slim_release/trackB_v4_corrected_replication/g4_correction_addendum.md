# G4 correction addendum — observable-information depth tuning

**Created:** 2026-12-06, before generating the corrected G4 tuning/held-out seed family.

The original G4 depth-3 evaluator selected the depth-3 reward using the latent high/low quality label, although the controller's available observation is the noisy screen. This is the same information-leakage defect identified in the original G1 evaluator. Therefore, the original G4 depth-selection and held-out depth-3 scores are not valid estimates of a deployable public-observation policy. The allocator portion of the original G4 used the public screen through `dynamic_completed` and remains a separate historical development result, but the overall G4 pass is withdrawn pending this corrected run.

Corrected procedure: use 16 fresh tuning roots and 16 disjoint fresh held-out roots. For each root, draw latent quality and a screen result; the depth-3 policy is valued using the posterior P(high | screen), never latent quality. Depth 1 and depth 2 remain chance-level because the XOR terminal action cannot improve until both diagnostics are observed. Tune allocator signal weight over {0, 0.5, 1} on tuning roots only. Evaluate selected depth and weight on the disjoint held-out roots. This remains a development/fidelity gate, not confirmatory superiority evidence.
