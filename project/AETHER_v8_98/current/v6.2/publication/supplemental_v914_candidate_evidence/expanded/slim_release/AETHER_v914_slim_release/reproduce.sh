#!/usr/bin/env bash
# Reproduces the Track B v4 corrected replication and the v9.14 analyses, and compares every output to the shipped copy.
set -euo pipefail
cd "$(dirname "$0")"
python3 -m pip install -q -r requirements.txt 2>/dev/null || python3 -m pip install -q --break-system-packages -r requirements.txt
TMP=$(mktemp -d); cp -r trackB_v4_corrected_replication/results "$TMP/tb"; cp -r v9_14/results "$TMP/v914"
(cd trackB_v4_corrected_replication && python3 run_independent_replication.py >/dev/null && python3 run_corrected_g4.py >/dev/null)
(cd v9_14 && python3 run_s1_s2.py >/dev/null)
python3 - "$TMP" <<'PY'
import hashlib, sys, pathlib
tmp=pathlib.Path(sys.argv[1]); bad=0
checks=[("tb",pathlib.Path("trackB_v4_corrected_replication/results"),["G1_raw.json","G2_raw.json","G3_raw.json","H2_raw.json","H3_H4_raw.json","corrected_G4_results.json"]),
        ("v914",pathlib.Path("v9_14/results"),["s1_s2_results.json","s2_allocation_regime_map.csv","s2_stopping_regime_map.csv"])]
for tag,new,files in checks:
    for f in files:
        a=hashlib.sha256((tmp/tag/f).read_bytes()).hexdigest(); b=hashlib.sha256((new/f).read_bytes()).hexdigest()
        print(("IDENTICAL " if a==b else "DIFFERENT ")+f); bad+= a!=b
sys.exit(1 if bad else 0)
PY
python3 -m pytest -q -p no:cacheprovider v9_14/tests trackB_v4_corrected_replication/test_independent_audit.py
echo "REPRODUCTION OK"
