#!/usr/bin/env python3
"""Audit a locally supplied BBRL source ZIP without building or executing it."""
import argparse, json
from pathlib import Path
from aether_v6.bayes_rl_bbrl_local_conformance_v881 import audit_local_bundle

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("source_archive", type=Path)
p.add_argument("--output", type=Path, required=True)
p.add_argument("--intake-record", type=Path)
p.add_argument("--s2", type=Path)
p.add_argument("--s3", type=Path)
a = p.parse_args()
r = audit_local_bundle(source_archive=a.source_archive, output_dir=a.output,
                        intake_record_path=a.intake_record, s2_pdf=a.s2, s3_pdf=a.s3)
print(json.dumps({"schema": r["schema"], "provenance_verified": r["provenance"]["verified"],
                  "tree_sha256": r["source_tree"]["tree_sha256"], "blockers": r["blockers"]}, indent=2))
