"""Paired sampled Z-test from BBRL paper Appendix C (v8.22)."""
from __future__ import annotations
import math
from statistics import NormalDist
SCHEMA="aether.bbrl.paired_z.v822"
PAPER="https://doi.org/10.1371/journal.pone.0157088"

def paired_sampled_z(scores_a, scores_b, *, alpha=0.05, dispersion="conventional_sample_sd"):
    if len(scores_a)!=len(scores_b): raise ValueError("paired score arrays must have equal length")
    n=len(scores_a)
    if n<2: raise ValueError("at least two paired MDP scores are required")
    if not 0<alpha<0.5: raise ValueError("alpha must be in (0, 0.5)")
    diffs=[float(a)-float(b) for a,b in zip(scores_a,scores_b)]
    if not all(math.isfinite(x) for x in diffs): raise ValueError("scores must be finite")
    mean=sum(diffs)/n
    ss=sum((x-mean)**2 for x in diffs)
    pop_var=ss/n
    sample_var=ss/(n-1)
    if dispersion=="conventional_sample_sd": sd=math.sqrt(sample_var)
    elif dispersion=="paper_literal_mean_square_as_sigma": sd=pop_var
    else: raise ValueError("unknown dispersion interpretation")
    if sd==0:
      z=math.inf if mean>0 else (-math.inf if mean<0 else 0.0)
    else: z=mean/(sd/math.sqrt(n))
    critical=NormalDist().inv_cdf(1-alpha)
    significant=z>=critical
    return {"schema":SCHEMA,"source":PAPER,"source_location":"Appendix C, Steps 1-4 (author manuscript pp. 34-35)","n_pairs":n,"differences_A_minus_B":diffs,"mean_difference":mean,"sum_squared_deviation":ss,"population_variance":pop_var,"sample_variance":sample_var,"dispersion_interpretation":dispersion,"sigma_used_in_statistic":sd,"z_statistic":z,"alpha":alpha,"one_sided_critical_value":critical,"significant_A_greater_than_B":significant,"decision":"reject_equal_means_in_favor_of_A_greater" if significant else "fail_to_reject_null_no_significant_A_greater_difference","source_caveats":["Appendix C labels s_bar_d as a standard-deviation estimate but prints the mean squared deviation (variance) formula without a square root; it then uses sigma_d in the standard-error denominator. The supplement and manuscript are not silently reconciled here.","The paper defines H0: mu_d=0 and H_alpha: mu_d>0, so this is a directional one-sided test; reverse the paired order to test B>A.","The paper says accept H0 when Z is below threshold. This implementation reports fail-to-reject, not acceptance, to avoid treating non-significance as proof of equality."],"scope":"paired MDP-level scores on the same sampled MDPs; not independent unpaired samples"}
