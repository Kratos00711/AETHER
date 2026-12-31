import hashlib,json
from pathlib import Path
ROOT=Path(__file__).parents[1]

def test_external_review_packet_is_hash_bound_but_not_falsely_marked_reviewed():
    p=json.loads((ROOT/'diagnostics/EXTERNAL_COMPARATOR_REVIEW_PACKET_v752.json').read_text())
    assert p['review_status']=='NOT_REVIEWED'
    assert p['external_reviewer_obtained'] is False
    for item in p['source_files']:
        data=(ROOT/item['path']).read_bytes()
        assert len(data)==item['bytes']
        assert hashlib.sha256(data).hexdigest()==item['sha256']
    unsigned=dict(p); digest=unsigned.pop('packet_sha256')
    canonical=json.dumps(unsigned,sort_keys=True,separators=(',',':')).encode()
    assert hashlib.sha256(canonical).hexdigest()==digest
