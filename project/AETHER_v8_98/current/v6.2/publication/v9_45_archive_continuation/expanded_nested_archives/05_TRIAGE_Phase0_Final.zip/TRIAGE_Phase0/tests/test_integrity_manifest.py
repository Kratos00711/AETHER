import hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def test_checksum_manifest_entries_match_current_files():
    manifest=ROOT/'SHA256SUMS.txt'
    assert manifest.is_file()
    for line in manifest.read_text(encoding='utf-8').splitlines():
        digest, rel=line.split('  ',1)
        assert hashlib.sha256((ROOT/rel).read_bytes()).hexdigest()==digest, rel
def test_original_master_plan_hash_recorded():
    line=next(x for x in (ROOT/'SHA256SUMS.txt').read_text().splitlines() if x.endswith('  source/TRIAGE_Master_Plan_v1.md'))
    assert line.split()[0]==hashlib.sha256((ROOT/'source/TRIAGE_Master_Plan_v1.md').read_bytes()).hexdigest()
