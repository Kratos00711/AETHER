"""Evidence-bounded semantics record for BBRL 2016 Algorithm 11.

No BEB-BBRL agent is implemented here. The published pseudocode divides by
an observed transition count, but leaves the zero-count case undefined.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class BEBBBRLSemanticsAssessment:
    algorithm: str = "Castronovo et al. (2016), Algorithm 11"
    bonus_expression: str = "beta / c_<s,a,s'>^(t)"
    count_definition: str = "number of times transition <s,a,s'> has been observed at time t"
    count_source: str = "published prose defines an observation count; it does not explicitly equate it to prior Dirichlet concentration"
    zero_count_case: str = "undefined in the pseudocode and prose"
    prior_pseudocount_inclusion: str = "not established by accessible source text"
    implementation_status: str = "BLOCKED_ZERO_COUNT_SEMANTICS_UNRESOLVED"


def assessment() -> BEBBBRLSemanticsAssessment:
    return BEBBBRLSemanticsAssessment()
