import argparse,json
from aether_v6.bayes_rl_bbrl_semantic_contract_v799 import validate_semantic_record
p=argparse.ArgumentParser(); p.add_argument("record_json"); a=p.parse_args()
with open(a.record_json,encoding="utf-8") as f: record=json.load(f)
print(json.dumps(validate_semantic_record(record),indent=2))
