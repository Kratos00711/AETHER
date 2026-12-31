"""Phase 0 package-integrity checks; intentionally does not implement TRIAGE."""
from __future__ import annotations
import csv, re, sys, hashlib
from datetime import date
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
REQUIRED_DOCS = [
    "source/TRIAGE_Master_Plan_v1.md", "docs/PHASE0_FINAL_REPORT.md", "docs/research_design.md",
    "docs/phase0_risk_register.md", "docs/P0_CHECKLIST.md", "docs/P0_DEVIATIONS.md",
    "novelty/claim_chart.md", "novelty/claim_chart.csv", "novelty/reference_library.md",
    "novelty/reading_log.md", "novelty/search_log.csv", "novelty/alert_setup.md",
    "novelty/red_team_request_template.md", "novelty/TRIAGE_arxiv_feeds.opml",
    "prereg/prereg_v0_draft.md", "configs/t1.yaml", "configs/t1_proposal.yaml",
    "requirements-py313.lock", "requirements-py313.txt", "pyproject.toml",
    "TEST_RESULTS.txt", "SHA256SUMS.txt", ".python-version", ".github/workflows/tests.yml",
    "scripts/check_phase0.py", "scripts/check_runtime_lock.py",
    "tests/test_claim_chart.py", "tests/test_environment_contracts.py",
    "tests/test_math_design_contracts.py", "tests/test_phase0_smoke.py",
    "tests/test_integrity_manifest.py",
]
REQUIRED_COLUMNS = {"claim_id", "claim_text", "reference_id", "reference_short_title", "overlap_relevance", "verdict", "inspection_status", "source_sections_reviewed", "date_checked"}

def check() -> list[str]:
    errors: list[str] = []
    for rel in REQUIRED_DOCS:
        p = ROOT / rel
        if not p.is_file() or p.stat().st_size == 0:
            errors.append(f"missing or empty: {rel}")
    chart = ROOT / "novelty/claim_chart.csv"
    rows = []
    if chart.exists():
        with chart.open(encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f); rows = list(reader)
            missing = REQUIRED_COLUMNS - set(reader.fieldnames or [])
            if missing: errors.append(f"claim chart missing columns: {sorted(missing)}")
    library = (ROOT / "novelty/reference_library.md").read_text(encoding="utf-8") if (ROOT / "novelty/reference_library.md").exists() else ""
    reading = (ROOT / "novelty/reading_log.md").read_text(encoding="utf-8") if (ROOT / "novelty/reading_log.md").exists() else ""
    for cid in [f"C{i}" for i in range(1,7)]:
        selected = [r for r in rows if r.get("claim_id") == cid]
        refs = {r.get("reference_id") for r in selected}
        if len(refs) < 5: errors.append(f"{cid}: fewer than five distinct references ({len(refs)})")
        if len(refs) != len(selected): errors.append(f"{cid}: duplicate reference row")
        for row in selected:
            rid=row.get("reference_id", "")
            if f"| {rid} |" not in library: errors.append(f"{cid}: {rid} absent from bibliography")
            if row.get("inspection_status") != "full_text_main_body_reviewed": errors.append(f"{cid}/{rid}: not marked main-text reviewed")
            if not row.get("source_sections_reviewed", "").strip(): errors.append(f"{cid}/{rid}: no sections documented")
            if f"| {rid} " not in reading: errors.append(f"{cid}/{rid}: missing reading-log entry")
            try: date.fromisoformat(row.get("date_checked", ""))
            except ValueError: errors.append(f"{cid}/{rid}: invalid date")
            if row.get("verdict") not in {"OVERLAP", "PARTIAL"}: errors.append(f"{cid}/{rid}: unsupported verdict")
    if "NO_MATCH_FOUND" in chart.read_text(encoding="utf-8") if chart.exists() else False:
        errors.append("claim chart must not assert NO_MATCH_FOUND on this bounded search")
    if (ROOT/"source/TRIAGE_Master_Plan_v1.md").exists():
        if "Claim chart has ≥ 5 nearest papers per claim, each read, not guessed" not in (ROOT/"source/TRIAGE_Master_Plan_v1.md").read_text(encoding="utf-8"):
            errors.append("the preserved master plan does not contain the expected P0 gate text")
    # Project declares a Python 3.13 target, CI exact-pins the requested patch, and the lock is all exact.
    pyproject=(ROOT/"pyproject.toml").read_text(encoding="utf-8") if (ROOT/"pyproject.toml").exists() else ""
    if 'requires-python = ">=3.13,<3.14"' not in pyproject: errors.append("pyproject Python target mismatch")
    if (ROOT/".python-version").read_text().strip() != "3.13.5": errors.append(".python-version mismatch")
    ci=(ROOT/".github/workflows/tests.yml").read_text(encoding="utf-8") if (ROOT/".github/workflows/tests.yml").exists() else ""
    if "python-version: '3.13.5'" not in ci: errors.append("CI not pinned to Python 3.13.5")
    for line in (ROOT/"requirements-py313.lock").read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.lstrip().startswith("#") and not re.fullmatch(r"[A-Za-z0-9_.-]+==[^;]+", line.strip()):
            errors.append(f"lock entry not exactly pinned: {line}")
    search=(ROOT/"novelty/search_log.csv")
    if search.exists():
        with search.open(encoding="utf-8", newline="") as f:
            srows=list(csv.DictReader(f))
        if len(srows)<25: errors.append(f"search log unexpectedly short: {len(srows)} records")
        if any(not r.get("screening_note", "").strip() for r in srows): errors.append("search log has blank screening note")
    opml=(ROOT/"novelty/TRIAGE_arxiv_feeds.opml").read_text(encoding="utf-8") if (ROOT/"novelty/TRIAGE_arxiv_feeds.opml").exists() else ""
    if opml.count('type="rss"') < 8: errors.append("prepared OPML must contain eight or more RSS feeds")
    # Verify the release checksum manifest, including the unmodified master-plan copy.
    manifest=ROOT/"SHA256SUMS.txt"
    if manifest.exists():
        for line in manifest.read_text(encoding="utf-8").splitlines():
            parts=line.split("  ",1)
            if len(parts)!=2: errors.append(f"malformed SHA256 manifest line: {line}"); continue
            expected, rel=parts
            target=ROOT/rel
            if not target.is_file(): errors.append(f"manifest target missing: {rel}"); continue
            actual=hashlib.sha256(target.read_bytes()).hexdigest()
            if actual!=expected: errors.append(f"SHA256 mismatch: {rel}")
    prereg=(ROOT/"prereg/prereg_v0_draft.md").read_text(encoding="utf-8") if (ROOT/"prereg/prereg_v0_draft.md").exists() else ""
    if "NOT FROZEN" not in prereg: errors.append("preregistration must remain explicitly unfrozen")
    if "no test seeds have been generated" not in prereg.lower(): errors.append("seed-use boundary not documented")
    return errors

if __name__ == "__main__":
    errors=check()
    if errors:
        print("PHASE0 CHECK FAILED")
        for e in errors: print(f" - {e}")
        raise SystemExit(1)
    print("PHASE0 CHECK PASSED")
    print(f"Required documents present: {len(REQUIRED_DOCS)}")
    print("Six claims: five distinct full-main-text-reviewed references each")
    print("Python target, exact-pinned lock structure, search log, OPML and unfrozen prereg checked")
