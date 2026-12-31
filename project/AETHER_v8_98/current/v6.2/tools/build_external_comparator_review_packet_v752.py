#!/usr/bin/env python3
"""Build a hash-bound external review packet; does not claim a review occurred."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[1]
SOURCES=[
 'src/aether_v6/bamcp.py','src/aether_v6/arena.py',
 'src/aether_v6/bamcp_exact_reference_v749.py',
 'src/aether_v6/comparator_toy_validation_v744.py',
 'src/aether_v6/comparator_fidelity_v741.py',
 'src/aether_v6/bmps.py','src/aether_v6/bandit_baselines.py',
 'src/aether_v6/ids_quadrature.py','src/aether_v6/voc.py',
 'src/aether_v6/budget_objective_contract_v742.py',
 'src/aether_v6/local_calibration_loader_v748.py',
 'src/aether_v6/matched_comparison_contract_v751.py',
 'tests/test_bamcp_exact_reference_v749.py',
 'tests/test_matched_comparison_contract_v751.py',
 'tests/test_g4_eligibility_v753.py',
 'diagnostics/LOCAL_NATIVE_WORK_CALIBRATION_v750.json',
 'diagnostics/COMPARATOR_ADVERSARIAL_REVIEW_v747.json',
]
items=[]
for rel in SOURCES:
 p=ROOT/rel
 if not p.is_file(): raise SystemExit(f'missing review source: {rel}')
 b=p.read_bytes(); items.append({'path':rel,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
payload={
 'schema':'aether.external-comparator-review-packet.v1','packet_id':'v7.52',
 'review_status':'NOT_REVIEWED','external_reviewer_obtained':False,
 'purpose':'Independent scrutiny of comparator source fidelity, toy-oracle validity, and budget-comparison assumptions',
 'review_scope':['KG','IDS/V-IDS','BMPS','Dynamic VOC','BAMCP'],
 'source_files':items,
 'review_questions':[
  'Are the named methods faithful to the cited canonical algorithms within the declared restricted domain?',
  'Are the toy references mathematically independent of the production code paths and correctly derived?',
  'Does BAMCP sample one static latent model per simulation and preserve correct Bayes-adaptive histories?',
  'Are the rollout policy, exploration rule, terminal treatment, and action semantics disclosed and acceptable?',
  'Do local timing factors measure the declared native operations without hidden work or systematic timer bias?',
  'Are the bootstrap intervals and their small-sample limitations represented correctly?',
  'Does the matched-budget contract compare the same objective, protocol, workload and hardware where required?',
  'Which comparator families, if any, should remain ineligible for confirmatory comparison and why?'
 ],
 'required_reviewer_declaration':{'name_or_persistent_reviewer_id':None,'affiliation':None,'independence_and_conflicts':None,'review_date':None,'signature_or_verifiable_attestation':None},
 'review_findings':None,
 'limitations':['packet construction is not an external review','source hashes establish identity, not correctness','no confirmatory data or experiments are included','reviewer must inspect canonical references independently']
}
canonical=json.dumps(payload,sort_keys=True,separators=(',',':')).encode()
payload['packet_sha256']=hashlib.sha256(canonical).hexdigest()
out=ROOT/'diagnostics'/'EXTERNAL_COMPARATOR_REVIEW_PACKET_v752.json'
out.write_text(json.dumps(payload,indent=2,sort_keys=True)+'\n')
print(out)
