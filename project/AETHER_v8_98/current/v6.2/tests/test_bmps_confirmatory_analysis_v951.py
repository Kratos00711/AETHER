import pytest
from tools.analyze_bmps_confirmatory_panel_v951 import ARMS,COSTS,analyze_payload,_require_effective_gates

def _payload(n=8):
    rows=[]
    for k in ARMS:
        for ci,cost in enumerate(COSTS):
            for r in range(n):
                b=.4+.001*r-.0001*ci; d=b+.02-.001*ci; lb=b+.02; ld=d+.02
                rows.append({'arms':k,'cost':cost,'world_sha256':f'{k}-{ci}-{r}','bmps_posterior_expected_net_reward':b,'depth2_posterior_expected_net_reward':d,'paired_depth2_minus_bmps':d-b,'bmps_latent_world_net_reward':lb,'depth2_latent_world_net_reward':ld})
    return {'arms':list(ARMS),'costs':list(COSTS),'outcome_rows':rows,'classification':'test_fixture'}

def test_analysis_reports_stratified_holm_and_mde_decision():
    out=analyze_payload(_payload(),bootstrap_seed=1234,bootstrap_replicates=1000,expected_n=8,enforce_confirmatory=False)
    assert out['observed_paired_worlds']==4*7*8
    assert all(v['estimate']>.01 for v in out['primary_summaries'].values())
    assert all(v['holm_adjusted_bootstrap_p']<=.05 for v in out['primary_summaries'].values())

def test_analysis_fails_closed_on_missing_pair():
    data=_payload();data['outcome_rows'].pop()
    with pytest.raises(ValueError,match='incomplete cell'):
        analyze_payload(data,bootstrap_seed=1,bootstrap_replicates=1000,expected_n=8,enforce_confirmatory=False)

def test_analysis_cli_contract_rejects_unauthorized_payload():
    with pytest.raises(ValueError,match='authorized confirmatory'):
        analyze_payload(_payload(),bootstrap_seed=1,bootstrap_replicates=1000,expected_n=8,enforce_confirmatory=True)

def test_gate_contract_rejects_current_open_stage2():
    with pytest.raises(ValueError,match='Stage 2 is open'):
        _require_effective_gates({'overall_stage2_status':'OPEN_NOT_FROZEN','confirmatory_seed_generation_authorized':False,'gates':[]})

def test_gate_contract_requires_p7_p8_p9_and_effective_p11():
    gates=[{'gate':name,'status':'CLOSED'} for name in ('P7','P8','P9')]
    gates.append({'gate':'P11','status':'EFFECTIVE_OWNER_AUTHORIZATION'})
    _require_effective_gates({'overall_stage2_status':'READY','confirmatory_seed_generation_authorized':True,'gates':gates})
    gates[1]['status']='OPEN'
    with pytest.raises(ValueError,match='P8 is not closed'):
        _require_effective_gates({'overall_stage2_status':'READY','confirmatory_seed_generation_authorized':True,'gates':gates})

