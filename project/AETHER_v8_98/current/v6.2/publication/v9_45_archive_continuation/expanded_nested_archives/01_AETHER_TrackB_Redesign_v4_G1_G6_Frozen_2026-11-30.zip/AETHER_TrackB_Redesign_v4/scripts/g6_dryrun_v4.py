from __future__ import annotations
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, seeds
from aether_v4.model import exact_depth_limited_value, exact_reference_values
from aether_v4.allocator import make_root, dynamic_completed, normalized_return
from aether_v4.seed_ledger import SeedLedger

# This dry run consumes only one existing v4 DEVELOPMENT seed from each
# workflow; it never passes a confirmatory seed to a model or simulator.
ledger_path=ROOT/'configs'/'seed_use_ledger_v4.json'
ledger=SeedLedger(ledger_path)
ledger.assert_all_unused()
before=json.loads(ledger_path.read_text())
seed_g1=seeds('G1')[0]
seed_h3=seeds('G5_H3_H4')[0]
reference=exact_reference_values()
root=make_root(seed_h3)
chosen=dynamic_completed(root.public_view(),10,signal_weight=0.5)
ret=normalized_return(root,chosen)
checks={
 'development_g1_seed_loaded':seed_g1 is not None,
 'development_allocator_seed_loaded':seed_h3 is not None,
 'exact_reference_value':exact_depth_limited_value(3),
 'development_dynamic_completed_projects':list(chosen),
 'development_dynamic_return':ret,
 'confirmatory_ledger_unchanged':True,
 'confirmatory_consumed_count_before':before['consumed_count'],
}
after=json.loads(ledger_path.read_text())
checks['confirmatory_ledger_unchanged']=(before==after)
checks['all_confirmatory_roots_unused']=all(x['status']=='unused' for x in after['entries'].values())
checks['dry_run_pass']=all([checks['development_g1_seed_loaded'],checks['development_allocator_seed_loaded'],
  abs(checks['exact_reference_value']-0.7402)<1e-12,checks['confirmatory_ledger_unchanged'],checks['all_confirmatory_roots_unused']])
out={'gate':'G6','classification':'development_only_dry_run','confirmatory_outcomes_read':False,
     'confirmatory_seeds_consumed':0,'checks':checks}
(ROOT/'results'/'dev'/'g6_dryrun_v4.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print(json.dumps(out,indent=2))
if not checks['dry_run_pass']: raise SystemExit(1)
