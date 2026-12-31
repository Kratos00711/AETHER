#!/usr/bin/env python3
"""Build conservative G4 eligibility and development-protocol artifacts."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[1]
def sha(rel): return hashlib.sha256((ROOT/rel).read_bytes()).hexdigest()
protocol={
 'schema':'aether.development-only-comparator-protocol.v1','protocol_id':'AETHER-G4-DEV-v7.53',
 'evaluation_stage':'development_only','status':'SPECIFIED_NOT_EXECUTED',
 'objective':{'id':'finite-arena-expected-undiscounted-return','direction':'maximize','outcome':'episode_return','aggregation':'mean_over_fixed_toy_cases','terminal_rule':'finite_horizon_terminal_value_zero'},
 'toy_case_scope':[
  {'family':'KG','scope':'independent Beta-Bernoulli arms; one-step posterior-mean value of information'},
  {'family':'IDS','scope':'two-arm independent Beta-Bernoulli regret/information statistics'},
  {'family':'BMPS','scope':'two-arm finite computation-horizon Beta-Bernoulli metalevel DP'},
  {'family':'Dynamic VOC','scope':'independent Gaussian leaves; static two-leaf one-step VOC'},
  {'family':'BAMCP','scope':'two-context static Beta-Bernoulli Arena; finite horizon; exact Bayes-adaptive tiny oracle'}
 ],
 'budget_policy':{'native_counters':'always report method-specific native counters','equal_wallclock':'require same hardware, timing method, workload fingerprint, and measured wall-clock cap','joint_cap':'only permitted with matching local calibration model, hardware and workload fingerprints','universal_native_work_equivalence':False},
 'development_seed_manifest':{'purpose':'existing deterministic regression fixtures only; not confirmatory','seeds':[11,744]},
 'controls':['same objective and terminal rule','same case set and protocol digest','report native counters and wall time separately','no cross-hardware conversion','no tuning on held-out or confirmatory cases','report all failures and ineligible methods'],
 'authorization':{'confirmatory_experiments_authorized':False,'new_confirmatory_seeds_authorized':False,'gate_promotion_authorized':False,'paper_claim_authorized':False},
 'execution_status':'NO_BENCHMARK_EXECUTED_IN_V753'
}
proto_canonical=json.dumps(protocol,sort_keys=True,separators=(',',':')).encode()
protocol['protocol_sha256']=hashlib.sha256(proto_canonical).hexdigest()
(ROOT/'prereg'/'DEVELOPMENT_ONLY_COMPARATOR_PROTOCOL_v753.json').write_text(json.dumps(protocol,indent=2,sort_keys=True)+'\n')
methods={
 'KG':{'toy_reference':True,'canonical_published_case_reproduced':False,'scope':'one-step independent Beta-Bernoulli KG','known_limit':'does not establish correlated-normal KG or multi-step finite-horizon optimality'},
 'IDS/V-IDS':{'toy_reference':True,'canonical_published_case_reproduced':False,'scope':'independent Beta-Bernoulli regret and information statistics','known_limit':'Monte Carlo uncertainty and general model/domain parity remain unresolved'},
 'BMPS':{'toy_reference':True,'canonical_published_case_reproduced':False,'scope':'exact Beta-Bernoulli metalevel DP','known_limit':'does not validate learned feature-linear policy or broad domain generality'},
 'Dynamic VOC':{'toy_reference':True,'canonical_published_case_reproduced':False,'scope':'static two-leaf Gaussian one-step VOC','known_limit':'nested dynamic computation graph and general VOC policy remain unvalidated'},
 'BAMCP':{'toy_reference':True,'canonical_published_case_reproduced':False,'scope':'finite Beta-Bernoulli Arena; root-sampled static model; exact tiny Bayes-adaptive oracle comparison','known_limit':'does not establish complete paper reproduction, general-domain parity, or performance on larger trees'}
}
source_paths=['src/aether_v6/comparator_toy_validation_v744.py','src/aether_v6/bamcp_exact_reference_v749.py','src/aether_v6/local_calibration_loader_v748.py','src/aether_v6/matched_comparison_contract_v751.py','diagnostics/EXTERNAL_COMPARATOR_REVIEW_PACKET_v752.json','prereg/DEVELOPMENT_ONLY_COMPARATOR_PROTOCOL_v753.json']
report={
 'schema':'aether.g4-comparator-eligibility.v1','assessment_id':'v7.53','gate':'G4','gate_status':'OPEN_NOT_PASSED',
 'review_status':'EXTERNAL_REVIEW_PENDING','external_reviewer_obtained':False,
 'methods':methods,
 'global_requirements':{'canonical_reference_case_reproduction':False,'external_independent_review':False,'matched_budget_empirical_parity_demonstrated':False,'cross_domain_generalization_demonstrated':False},
 'eligibility_decision':'ALL_METHODS_DEVELOPMENT_ONLY_NOT_ELIGIBLE_FOR_CONFIRMATORY_COMPARATOR_CLAIMS',
 'blocking_reasons':['canonical published reference cases have not been independently reproduced','external independent reviewer has not completed review','matched-budget empirical parity has not been demonstrated on a frozen benchmark','current toy validations cover only restricted mathematical components'],
 'protocol_path':'prereg/DEVELOPMENT_ONLY_COMPARATOR_PROTOCOL_v753.json','protocol_sha256':protocol['protocol_sha256'],
 'source_files':[{'path':p,'sha256':sha(p)} for p in source_paths],
 'confirmatory_data_used':False,'confirmatory_experiments_run':False,'gate_promotion':False
}
canon=json.dumps(report,sort_keys=True,separators=(',',':')).encode(); report['report_sha256']=hashlib.sha256(canon).hexdigest()
(ROOT/'diagnostics'/'G4_COMPARATOR_ELIGIBILITY_v753.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
print('protocol',protocol['protocol_sha256'])
print('report',report['report_sha256'])
