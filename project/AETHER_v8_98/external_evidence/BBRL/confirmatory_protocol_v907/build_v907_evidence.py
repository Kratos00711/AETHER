import json, hashlib
from pathlib import Path
from aether_v6.bbrl_confirmatory_protocol_v907 import build_protocol, inspect_matrix_for_protocol, write_json_atomic
from aether_v6.bbrl_experiment_matrix_v905 import load_plan, verify_artifact_bindings
root=Path(__file__).resolve().parents[3]
evd=root/'external_evidence/BBRL'
plan_path=evd/'experiment_matrix_v905/V9_05_GC_PAIRED_CONDITION_PLAN.json'
plan=load_plan(plan_path)
input_path=evd/'native_pilot_v895/data/experiments/v895-GC-30mdp-safe.dat'
accurate=evd/'native_pilot_v894/data/distributions/GC-distrib.dat'
inaccurate=evd/'BBRL-master/data/distributions/UGC-distrib.dat'
bindings={}
for row in plan['conditions']:
    bindings[row['condition_id']]={'input_path':str(input_path),'prior_path':str(accurate if row['prior']=='accurate' else inaccurate)}
artifact_audit=verify_artifact_bindings(plan,bindings)
protocol=build_protocol()
parsed=json.loads((evd/'native_pilot_v895/GC_PARSED_RESULT.json').read_text())
observed=parsed['parsed']['mdp_count']
gate=inspect_matrix_for_protocol(protocol,plan,observed_mdp_count=observed,artifact_bindings_admitted=artifact_audit['admitted'])
write_json_atomic(Path(__file__).with_name('V9_07_FROZEN_CONFIRMATORY_PROTOCOL.json'),protocol)
write_json_atomic(Path(__file__).with_name('V9_07_ARTIFACT_REVALIDATION.json'),artifact_audit)
write_json_atomic(Path(__file__).with_name('V9_07_CONFIRMATORY_ADMISSION_GATE.json'),gate)
print(json.dumps({'artifact_bindings_admitted':artifact_audit['admitted'],'observed_mdp_count':observed,'gate':gate},indent=2))
