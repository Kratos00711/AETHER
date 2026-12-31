import json
from pathlib import Path
import numpy as np

def test_v917_confirmatory_result_recomputes():
    base=Path(__file__).parent
    d=json.loads((base/'results'/'v9_17_trackb_confirmatory_raw_and_analysis.json').read_text())
    rows=d['raw_rows']; x=np.array([r['dynamic']-r['fixed_prior'] for r in rows])
    assert len(x)==206
    assert abs(x.mean()-d['paired_difference_mean'])<1e-14
    assert abs(x.std(ddof=1)-d['paired_difference_sd'])<1e-14
    assert len({r['root_seed'] for r in rows})==206
    assert d['pilot_excluded'] is True and d['cost_difference']==0.0
    src=(base/'run_independent_replication.py').read_text()
    assert 'dy,eq,fx=allocation_choices(pos)' in src
