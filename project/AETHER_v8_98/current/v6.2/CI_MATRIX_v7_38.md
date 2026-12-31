# AETHER cross-platform CI matrix (v7.38)

The workflow `.github/workflows/aether-tests.yml` defines 9 jobs: Ubuntu, macOS and Windows across Python 3.11, 3.12 and 3.13. It installs the required scientific Python dependencies and runs the complete pytest suite with `PYTHONPATH=src`.

**Execution status:** this repository snapshot was validated only in the current Linux x86_64 / Python 3.13.5 environment. The macOS, Windows and alternate Python jobs are configured but have not been run from this environment. CPU-only PyTorch is available locally; CUDA/GPU determinism remains unverified. Optional DQN tests may be skipped in CI environments that do not install the optional PyTorch dependency.

The workflow is a CI definition, not evidence that any remote job has executed or passed. Do not cite its existence as cross-platform validation.
