# B0 → Definitions v2 change log

1. Replaced the single-root-output reading of `pi_A(D,Z;C)` with a randomized, history-dependent policy induced by replanning at every real decision.
2. Defined the complete private random stream `Z_{1:H}` and explicitly averaged over fresh computation randomness at every replan.
3. Clarified that real observations update real history while private simulated observations remain private.
4. Made conditional independence a per-replan implementation requirement and identified RNG/hidden-state/CRN leakage tests.
5. Added the exact paired reference-error effect: an undershooting BA reference inflates EVPI_ref and deflates R_comp,ref by the residual gap when the PI reference is exact; the sum can remain unchanged.
6. Added explicit caveat for approximate PI references and possible negative reference-relative computational gaps.
7. Expanded the calibration ladder to measure component split sensitivity and residual reference gap.
8. Preserved exact-DP small-instance calibration and reference-relative large-instance convention.
