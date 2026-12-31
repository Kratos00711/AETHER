"""Fail-closed paired comparison contract for development-only evaluations."""
from __future__ import annotations
from dataclasses import dataclass
import re
from .budget_objective_contract_v742 import ObjectiveSpec, BudgetEvidence, WorkConversionModel, compare_objectives, compare_budget_evidence
_SHA=re.compile(r'^[0-9a-f]{64}$')

@dataclass(frozen=True)
class MatchedComparisonContract:
    comparator_id: str
    implementation_sha256: str
    run_protocol_sha256: str
    evaluation_stage: str
    objective: ObjectiveSpec
    budget: BudgetEvidence
    def validate(self):
        if not isinstance(self.comparator_id,str) or not self.comparator_id.strip():
            raise ValueError('comparator_id required')
        if not _SHA.fullmatch(self.implementation_sha256): raise ValueError('invalid implementation digest')
        if not _SHA.fullmatch(self.run_protocol_sha256): raise ValueError('invalid run protocol digest')
        if self.evaluation_stage!='development_only':
            raise ValueError('this contract only authorizes development_only evaluations')
        self.objective.validate(); self.budget.validate()
        return self


def compare_matched_contracts(left: MatchedComparisonContract, right: MatchedComparisonContract, *,
                              conversion_model: WorkConversionModel | None=None):
    left.validate(); right.validate(); reasons=[]
    ok_obj, obj_reasons=compare_objectives(left.objective,right.objective)
    ok_budget, budget_reasons=compare_budget_evidence(left.budget,right.budget,conversion_model=conversion_model)
    if not ok_obj: reasons.extend(obj_reasons)
    if not ok_budget: reasons.extend(budget_reasons)
    if left.run_protocol_sha256!=right.run_protocol_sha256: reasons.append('RUN_PROTOCOL_MISMATCH')
    if left.evaluation_stage!=right.evaluation_stage: reasons.append('EVALUATION_STAGE_MISMATCH')
    return not reasons,tuple(dict.fromkeys(reasons))
