# v9.00 Native CLI preflight

The JSON summary records two real-binary checks through the new budgeted pipeline adapter. `BBRL-DDS --help` returned 0 and passed. `BBRL-zlib --help` did not finish under the deliberate 0.5-second cap, was terminated, and was invalidated. This does not establish whether `--help` is a supported BBRL-zlib command and is not a decompression test. Binary SHA-256 values and sizes are in `PIPELINE_SUMMARY.json`.
