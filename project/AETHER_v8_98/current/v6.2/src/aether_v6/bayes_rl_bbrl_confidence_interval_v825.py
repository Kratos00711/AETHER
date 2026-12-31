"""Section 3.1 BBRL performance interval audit (v8.25).

The paper prints mean +/- 2*sigma/N while calling sigma the empirical SD.
This module preserves that literal expression and separately computes a
conventional normal-approximation interval for the mean. It does not assert
which expression the original BBRL exporter used internally.
"""
from __future__ import annotations
import math
from statistics import NormalDist, mean, stdev
SCHEMA = "aether.bbrl.confidence_interval.v825"
PAPER = "https://doi.org/10.1371/journal.pone.0157088"

def compare_intervals(observations, *, confidence=0.95):
    xs=[float(x) for x in observations]
    n=len(xs)
    if n < 2: raise ValueError("at least two independent MDP-level observations are required")
    if not all(math.isfinite(x) for x in xs): raise ValueError("observations must be finite")
    if not 0.5 < confidence < 1.0: raise ValueError("confidence must be in (0.5, 1)")
    mu=mean(xs)
    # The paper calls sigma the empirical standard deviation; sample SD (ddof=1)
    # is used as the conventional estimator and is explicitly identified.
    sigma=stdev(xs)
    alpha=1.0-confidence
    z=NormalDist().inv_cdf(1-alpha/2)
    paper_half=2.0*sigma/n
    normal_half=z*sigma/math.sqrt(n)
    def interval(h): return [mu-h,mu+h]
    return {
      "schema":SCHEMA,"source":PAPER,"source_location":"Section 3.2, protocol steps 2-4 and displayed 95% interval; author manuscript pp. 5-6; PLOS article Section 3.2",
      "n_mdp_level_observations":n,"observations":xs,"mean":mu,
      "standard_deviation":sigma,"standard_deviation_convention":"sample SD, ddof=1",
      "confidence_level":confidence,"normal_critical_value":z,
      "paper_printed_expression":{"formula":"mean +/- 2*sigma/N","half_width":paper_half,"interval":interval(paper_half),"source_status":"literal transcription; not silently corrected"},
      "conventional_normal_mean_interval":{"formula":"mean +/- z_(1-alpha/2)*s_sample/sqrt(N)","half_width":normal_half,"interval":interval(normal_half),"source_status":"statistical comparison, not the paper's printed formula"},
      "half_width_ratio_conventional_to_printed":(normal_half/paper_half if paper_half else None),
      "assumptions_and_caveats":[
        "The paper describes sigma as the empirical standard deviation of observed returns and N as the number of sampled MDPs.",
        "Under independent, identically distributed MDP-level observations, the standard error of their sample mean scales as s/sqrt(N), not s/N.",
        "The conventional interval here uses a normal critical value and sample SD; for small N or non-normal observations, a Student-t or distribution-aware interval may be more appropriate.",
        "The paper's protocol samples one trajectory per MDP, so each observed return combines variation across sampled MDPs and trajectory randomness; the empirical SD is across these observed returns.",
        "The source does not establish whether the printed denominator N is a typographical error, an undocumented alternative convention, or mirrored by the original exporter. Native implementation evidence is still required.",
        "The displayed interval is for the estimated mean performance over the test distribution; it is not a confidence interval for an individual MDP return."
      ],
      "decision":"retain_both_source_literal_and_conventional_interpretation"
    }
