import json
from pathlib import Path
import hashlib

def test_adversarial_review_is_explicitly_bounded_and_source_bound():
    root=Path(__file__).parents[1]
    p=root/'diagnostics'/'COMPARATOR_ADVERSARIAL_REVIEW_v747.json'
    data=json.loads(p.read_text())
    assert data['external_reviewer']=='not obtained; no claim of external independent review'
    assert data['confirmatory_experiments_run'] is False
    assert len(data['findings'])==5
    for item in data['source_files']:
        raw=(root/item['path']).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==item['sha256']
