"""Integrated Section 3.1/3.2 statistical protocol audit (v8.27)."""
from .bayes_rl_bbrl_confidence_interval_v825 import compare_intervals
from .bayes_rl_bbrl_paired_z_v822 import paired_sampled_z
SCHEMA="aether.bbrl.protocol_audit.v827"
def build_protocol_audit():
 ci=compare_intervals([1.0,2.0,3.0,4.0,5.0])
 z=paired_sampled_z([5,7,6,9,8],[4,6,6,7,7])
 return {"schema":SCHEMA,"paper":"Castronovo et al. (2016), Benchmarking for Bayesian Reinforcement Learning","section_3_1_interval":{"paper_formula":"mean +/- 2*sigma/N","conventional_comparison":"mean +/- z*s/sqrt(N)","five_observation_fixture":{"paper_half_width":ci["paper_printed_expression"]["half_width"],"normal_half_width":ci["conventional_normal_mean_interval"]["half_width"],"ratio":ci["half_width_ratio_conventional_to_printed"]},"source_interpretation":"ambiguity retained; no silent correction"},"section_3_2_paired_test":{"one_sided":True,"same_MDP_pairing":True,"source_formula_ambiguity":"Appendix C's displayed dispersion expression is a mean squared deviation, while prose labels it standard deviation","implementation_modes":["conventional_sample_sd","paper_literal_mean_square_as_sigma"],"smoke_fixture_z":z["z_statistic"]},"interpretive_boundary":"Neither statistical reconstruction is asserted to reproduce the original C++ exporter until native source and S3 are inspected","source_gates_unchanged":True}
