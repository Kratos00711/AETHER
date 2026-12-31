import pytest
from aether_v6.bayes_rl_bbrl_appendix_b_v821 import GC_THETA,GDL_THETA,GRID_THETA,build_benchmark_contract
from aether_v6.bayes_rl_bbrl_paired_z_v822 import paired_sampled_z
from aether_v6.bayes_rl_bbrl_appendix_audit_v823 import build_appendix_audit
def test_appendix_b_tensor_shapes_and_weights():
 assert GC_THETA.shape==(5,3,5); assert GDL_THETA.shape==(9,2,9); assert GRID_THETA.shape==(25,4,25)
 assert GC_THETA[4,0].tolist()==[1,1,0,0,1]
 assert GC_THETA[4,0].sum()==3 and GDL_THETA[0,0].sum()==2
def test_grid_goal_resets_and_reward_edges():
 assert GRID_THETA[19,1,0]==1 and GRID_THETA[19,1,19]==1
 assert GRID_THETA[23,3,0]==1 and GRID_THETA[23,3,23]==1
 assert GRID_THETA[19,1,24]==0 and GRID_THETA[23,3,24]==0 # no inbound transition to terminal cell
def test_fdm_weights_not_normalized_probabilities():
 assert GC_THETA[0,0].sum()==2 and GC_THETA[0,0,0]==1
def test_paired_z_direction_and_pairing():
 a=paired_sampled_z([3,4,5,6],[1,2,3,4]); assert a['significant_A_greater_than_B']
 b=paired_sampled_z([1,2,3,4],[3,4,5,6]); assert not b['significant_A_greater_than_B']
def test_paired_z_reports_paper_ambiguity_and_modes():
 a=paired_sampled_z([1,2,3],[0,2,2]); b=paired_sampled_z([1,2,3],[0,2,2],dispersion='paper_literal_mean_square_as_sigma')
 assert a['sigma_used_in_statistic']==pytest.approx((1/3)**0.5)
 assert b['sigma_used_in_statistic']==pytest.approx(2/9)
 assert any('without a square root' in x for x in a['source_caveats'])
def test_paired_z_rejects_bad_pairs():
 with pytest.raises(ValueError): paired_sampled_z([1],[2])
 with pytest.raises(ValueError): paired_sampled_z([1,2],[1])
 with pytest.raises(ValueError): paired_sampled_z([1,float('nan')],[1,2])
def test_cross_document_discrepancy_is_preserved():
 c=build_benchmark_contract(); assert c['GC']['theta'][4][0]==[1,1,0,0,1]
 assert c['known_cross_document_discrepancy']['paper_appendix_b']=='GC state-5 row [1,1,0,0,1]'
def test_integrated_audit_does_not_claim_supplements_downloaded():
 a=build_appendix_audit(); assert not a['supplement_access']['pdf_bytes_downloaded']; assert a['research_gates_unchanged']
