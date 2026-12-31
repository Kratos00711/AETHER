"""Track B v4 paper-release integrity audit (v9.11)."""
from pathlib import Path
import json, re

def audit(root: Path, package: Path) -> list[str]:
    errors=[]
    execution=root/"historical/TrackB_release_v4/execution"
    frozen=root/"historical/TrackB_release_v4/frozen_source/AETHER_TrackB_Redesign_v4"
    for rel in ["results/confirmatory_summary_v4.json","results/confirmatory_analysis_v4.json"]:
        if not (execution/rel).is_file(): errors.append(f"missing evidence: {rel}")
    for rel in ["prereg/trackB_v4_prereg.md","prereg/freeze_integrity_v4.json"]:
        if not (frozen/rel).is_file(): errors.append(f"missing freeze source: {rel}")
    figs=list((package/"figures").glob("fig*.png")) if (package/"figures").exists() else []
    if len(figs)!=7: errors.append(f"expected 7 figures, found {len(figs)}")
    for rel in ["main.tex","TrackB_v4_Manuscript_Submission_Draft.md","references.bib","README_OVERLEAF.md","V9_11_CLAIM_TO_EVIDENCE_REGISTER.json"]:
        if not (package/rel).is_file(): errors.append(f"missing package artifact: {rel}")
    tex=(package/"main.tex").read_text() if (package/"main.tex").exists() else ""
    if "\\begin{document}" not in tex or "\\end{document}" not in tex: errors.append("LaTeX document boundary missing")
    for m in re.findall(r"\\includegraphics(?:\[[^]]*\])?\{([^}]+)\}",tex):
        if not (package/m).is_file(): errors.append(f"missing figure referenced by TeX: {m}")
    refaudit=json.loads((package/"V9_11_REFERENCE_METADATA_AUDIT.json").read_text())
    if len(refaudit.get("items",[])) != 4: errors.append("expected four audited 2026 preprint metadata records")
    reg=json.loads((package/"V9_11_CLAIM_TO_EVIDENCE_REGISTER.json").read_text())
    if len(reg.get("claims",[]))<7: errors.append("claim register incomplete")
    if not any("same outcome estimand" in c.get("qualification","") for c in reg["claims"]): errors.append("H3/H4 dependency qualification missing")
    if not any("excluded" in x for x in reg.get("excluded_or_prohibited_claims",[])): errors.append("excluded-comparator guard missing")
    # Numerical anchor audit delegates to the existing frozen-result cross-check.
    return errors
