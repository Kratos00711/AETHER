"""Explicit objective matching and native-work conversion contracts (v7.42)."""
from __future__ import annotations
from dataclasses import dataclass
import math, re
_SHA=re.compile(r"^[0-9a-f]{64}$")

@dataclass(frozen=True)
class ObjectiveSpec:
    objective_id: str
    outcome_field: str
    direction: str
    evaluation_unit: str
    aggregation: str
    terminal_decision_rule: str
    test_seed_manifest_sha256: str
    def validate(self):
        for k in ("objective_id","outcome_field","evaluation_unit","aggregation","terminal_decision_rule"):
            if not isinstance(getattr(self,k),str) or not getattr(self,k).strip(): raise ValueError(f"{k} required")
        if self.direction not in ("maximize","minimize"): raise ValueError("direction must be maximize or minimize")
        if not isinstance(self.test_seed_manifest_sha256,str) or not _SHA.fullmatch(self.test_seed_manifest_sha256): raise ValueError("invalid test seed manifest digest")
        return self

@dataclass(frozen=True)
class WorkConversionModel:
    model_id: str
    reference_unit: str
    factors: tuple[tuple[str,float], ...]
    calibration_manifest_sha256: str
    hardware_fingerprint: str
    workload_fingerprint: str
    def validate(self):
        for k in ("model_id","reference_unit","hardware_fingerprint","workload_fingerprint"):
            if not isinstance(getattr(self,k),str) or not getattr(self,k).strip(): raise ValueError(f"{k} required")
        if not _SHA.fullmatch(self.calibration_manifest_sha256): raise ValueError("invalid calibration manifest digest")
        if not self.factors: raise ValueError("conversion factors required")
        seen=set()
        for unit,factor in self.factors:
            if not isinstance(unit,str) or not unit.strip() or unit in seen: raise ValueError("invalid or duplicate native unit")
            if isinstance(factor,bool) or not isinstance(factor,(int,float)) or not math.isfinite(factor) or factor<=0: raise ValueError("conversion factors must be finite and positive")
            seen.add(unit)
        return self
    def convert(self, native_unit: str, native_count: float) -> float:
        self.validate()
        if isinstance(native_count,bool) or not isinstance(native_count,(int,float)) or not math.isfinite(native_count) or native_count<0: raise ValueError("native_count must be finite and nonnegative")
        mapping=dict(self.factors)
        if native_unit not in mapping: raise ValueError(f"no calibrated conversion for native unit {native_unit!r}")
        return float(native_count)*mapping[native_unit]

@dataclass(frozen=True)
class BudgetEvidence:
    budget_mode: str
    native_work_unit: str
    native_work_count: float
    converted_work_count: float | None
    converted_work_model_id: str | None
    wallclock_seconds: float
    hardware_fingerprint: str
    wallclock_measurement_method: str
    workload_fingerprint: str = ""
    def validate(self):
        if self.budget_mode not in ("equal_simulation","equal_wallclock","joint_cap"): raise ValueError("unsupported budget mode")
        if not self.native_work_unit or not self.hardware_fingerprint or not self.wallclock_measurement_method or not self.workload_fingerprint: raise ValueError("budget evidence identity fields required")
        for k in ("native_work_count","wallclock_seconds"):
            v=getattr(self,k)
            if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or v<0: raise ValueError(f"{k} must be finite and nonnegative")
        if (self.converted_work_count is None)!=(self.converted_work_model_id is None): raise ValueError("converted count and model id must be supplied together")
        if self.converted_work_count is not None and (isinstance(self.converted_work_count,bool) or not isinstance(self.converted_work_count,(int,float)) or not math.isfinite(self.converted_work_count) or self.converted_work_count<0): raise ValueError("invalid converted work count")
        if self.converted_work_model_id is not None and (not isinstance(self.converted_work_model_id,str) or not self.converted_work_model_id.strip()): raise ValueError("invalid converted work model id")
        if self.budget_mode=="equal_wallclock" and self.wallclock_seconds<=0: raise ValueError("equal_wallclock requires positive measured wall time")
        if self.budget_mode=="joint_cap" and self.converted_work_count is None: raise ValueError("joint_cap requires calibrated converted-work evidence")
        return self


def compare_objectives(left: ObjectiveSpec, right: ObjectiveSpec) -> tuple[bool, tuple[str,...]]:
    left.validate(); right.validate(); reasons=[]
    for field,code in (("objective_id","OBJECTIVE_ID_MISMATCH"),("outcome_field","OUTCOME_FIELD_MISMATCH"),("direction","DIRECTION_MISMATCH"),("evaluation_unit","EVALUATION_UNIT_MISMATCH"),("aggregation","AGGREGATION_MISMATCH"),("terminal_decision_rule","TERMINAL_RULE_MISMATCH"),("test_seed_manifest_sha256","TEST_SEED_MANIFEST_MISMATCH")):
        if getattr(left,field)!=getattr(right,field): reasons.append(code)
    return not reasons,tuple(reasons)


def compare_budget_evidence(left: BudgetEvidence, right: BudgetEvidence, *,
                            conversion_model: WorkConversionModel | None = None) -> tuple[bool, tuple[str,...]]:
    left.validate(); right.validate(); reasons=[]
    if left.budget_mode!=right.budget_mode: reasons.append("BUDGET_MODE_MISMATCH")
    if left.workload_fingerprint!=right.workload_fingerprint: reasons.append("WORKLOAD_FINGERPRINT_MISMATCH")
    if left.budget_mode=="joint_cap" and conversion_model is None:
        reasons.append("NO_SHARED_CONVERSION_MODEL")
    if left.budget_mode=="equal_wallclock":
        if left.hardware_fingerprint!=right.hardware_fingerprint: reasons.append("HARDWARE_MISMATCH")
        if left.wallclock_measurement_method!=right.wallclock_measurement_method: reasons.append("WALLCLOCK_METHOD_MISMATCH")
        if abs(left.wallclock_seconds-right.wallclock_seconds)>max(1e-9,0.01*max(left.wallclock_seconds,right.wallclock_seconds)):
            reasons.append("WALLCLOCK_BUDGET_MISMATCH")
    elif left.budget_mode in ("equal_simulation","joint_cap"):
        if left.native_work_unit==right.native_work_unit:
            if abs(left.native_work_count-right.native_work_count)>1e-9:
                reasons.append("NATIVE_WORK_BUDGET_MISMATCH")
        elif conversion_model is None: reasons.append("NO_SHARED_CONVERSION_MODEL")
        if conversion_model is not None and (left.native_work_unit!=right.native_work_unit or left.budget_mode=="joint_cap"):
            conversion_model.validate()
            for ev in (left,right):
                if ev.converted_work_model_id!=conversion_model.model_id or ev.converted_work_count is None:
                    reasons.append("CONVERSION_MODEL_IDENTITY_MISMATCH")
                if ev.hardware_fingerprint!=conversion_model.hardware_fingerprint:
                    reasons.append("CONVERSION_HARDWARE_MISMATCH")
                if ev.workload_fingerprint!=conversion_model.workload_fingerprint:
                    reasons.append("CONVERSION_WORKLOAD_MISMATCH")
                try: expected=conversion_model.convert(ev.native_work_unit,ev.native_work_count)
                except ValueError: reasons.append("NATIVE_UNIT_NOT_CALIBRATED")
                else:
                    if ev.converted_work_count is not None and abs(expected-ev.converted_work_count)>max(1e-9,1e-9*abs(expected)):
                        reasons.append("CONVERTED_WORK_COUNT_MISMATCH")
            if left.converted_work_count is not None and right.converted_work_count is not None and abs(left.converted_work_count-right.converted_work_count)>max(1e-9,0.01*max(left.converted_work_count,right.converted_work_count)):
                reasons.append("CONVERTED_WORK_BUDGET_MISMATCH")
    return not reasons,tuple(dict.fromkeys(reasons))
