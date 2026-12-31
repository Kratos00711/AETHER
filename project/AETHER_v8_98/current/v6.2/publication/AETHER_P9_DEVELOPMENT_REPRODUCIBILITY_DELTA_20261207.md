# P9 development reproducibility delta — 2026-12-07

**Classification:** development source/environment snapshot only. This is not an analysis lock, preregistration, or authorization. The earlier snapshot is preserved byte-for-byte (SHA-256 `850e8795ed6c47ca717f510979ce29efa7ca9ae1b5415a9861fda1d98e857527`).

## Environment

- Python: `3.13.6 (tags/v3.13.6:4e66535, Aug  6 2025, 14:36:00) [MSC v.1944 64 bit (AMD64)]`
- Platform: `Windows-11-10.0.26300-SP0`
- `pip freeze` SHA-256: `fabe8aeaddd86551cb923f75f7bf8561c6a9ec2299fecd568e57a2136e210228` across 165 installed distributions.
- Key packages: {'numpy': '2.3.3', 'scipy': '1.18.1', 'scikit-learn': '1.9.1', 'pytest': '9.2.0', 'mpmath': '1.4.1', 'cloudpickle': '3.1.3'}

The freeze fingerprint matches the 2026-12-06 snapshot. Hashes for current RNG source files, focused tests, refreshed launcher scan and the active v9.28 comparison protocol are in the JSON companion. The focused synthetic suite passed **32 tests** with three existing warnings.

## Boundary and remaining P9 work

This delta records source state and environment identity after the latest RNG changes; it does not resolve protocol choices, freeze analysis scripts, declare resource parity, or establish independent reproduction. Stage 2 remains open/unfrozen; Stage 3 and confirmatory seed generation remain unauthorized. P9 and P10 remain open.
