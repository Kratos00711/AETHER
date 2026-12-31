# AETHER Current Status — v8.91

- Active development line: `current/v6.2`
- Latest checkpoint: `v8.91`
- Parent: `v8.90`
- BBRL source archive received, ZIP integrity verified, 349 entries, SHA-256 recorded.
- Source parser confirms BFS3 `--C` and SBOSS `--delta` are parsed separately.
- Native BBRL build succeeds with a documented C++11 compatibility flag in a disposable CMake copy; unmodified modern-default build fails due legacy dynamic exception specifications.
- Uploaded PDFs are byte-identical copies of the 2016 main paper, not S1/S2/S3.
- Still open: exact archive-to-release commit identity; official S1, S2, S3; full empirical reproduction.
- Focused AETHER BBRL/FDM regression: 334 passed, 910 deselected (13.45s).
