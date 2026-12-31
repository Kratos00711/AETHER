# Reproducing AETHER v6.1 development validation

From the `AETHER_v6_research_cycle` directory:

```bash
python -m pip install -r requirements.txt
PYTHONPATH=src python -m pytest -q
python -m compileall -q src tests
```

Expected test result on the 1 December 2026 audit run: **53 passed**.

The successful process-start smoke test uses a 15-second allowance because cold `spawn` startup is part of the measured interval on the audit runtime. This is a test-harness allowance only; it is not the scientific H4 threshold. The timeout test still verifies that the parent supervisor terminates a slow child.

The corrected VOC and G1 pilots are development-only. No v6 confirmatory seed manifest exists. Do not interpret unit-test success as proof of canonical baseline fidelity, G1 superiority, estimator calibration, runtime feasibility, or publication readiness.

SHA-256 verification:

```bash
sha256sum -c SHA256SUMS_v6.txt
```

The manifest intentionally excludes itself because a file cannot contain a stable hash of its own complete contents.
