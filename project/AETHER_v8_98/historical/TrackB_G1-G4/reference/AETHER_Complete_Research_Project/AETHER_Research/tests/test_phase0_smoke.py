import tomllib
from pathlib import Path
from triage import __version__
ROOT = Path(__file__).resolve().parents[1]

def test_package_version_matches_project_metadata():
    metadata=tomllib.loads((ROOT/'pyproject.toml').read_text(encoding='utf-8'))
    assert __version__ == metadata['project']['version'] == '1.8.0'

def test_project_targets_python_313():
    metadata=tomllib.loads((ROOT/'pyproject.toml').read_text(encoding='utf-8'))
    assert metadata['project']['requires-python'] == '>=3.13,<3.14'
    assert (ROOT/'.python-version').read_text().strip() == '3.13.5'

def test_phase0_report_exists_and_has_key_sections():
    report=(ROOT/'docs/PHASE0_FINAL_REPORT.md').read_text(encoding='utf-8')
    assert len(report)>8000
    for section in ['## Executive decision','## 3. Correct mathematical target','## 9. Phase 0 verdict','## 10. Owner approval list']:
        assert section in report

def test_master_plan_preserved():
    source=ROOT/'source/TRIAGE_Master_Plan_v1.md'
    assert source.is_file()
    assert 'TRIAGE: Think, Probe, or Act' in source.read_text(encoding='utf-8')

def test_triage_package_exposes_official_p3_p4_p5_p6_p7_implementation():
    init=(ROOT/'src/triage/__init__.py').read_text(encoding='utf-8')
    assert '__version__ = "1.8.0"' in init
    assert (ROOT/'src/triage/envs/arena_n.py').is_file()
    assert (ROOT/'src/triage/planners/triage_policy.py').is_file()
    assert (ROOT/'src/triage/planners/allocator.py').is_file()
    assert (ROOT/'src/triage/planners/probe.py').is_file()
    assert (ROOT/'src/triage/planners/bamcp.py').is_file()
    assert (ROOT/'src/triage/planners/arena_probe.py').is_file()
    assert (ROOT/'src/triage/models/changepoint.py').is_file()

def test_user_override_is_recorded():
    dev=(ROOT/'docs/P0_DEVIATIONS.md').read_text(encoding='utf-8')
    assert 'explicitly instructed' in dev
    assert 'Python 3.11' in dev and 'Python 3.13.5' in dev


def test_report_uses_project_reference_ids_not_internal_tool_tokens():
    report=(ROOT/'docs/PHASE0_FINAL_REPORT.md').read_text(encoding='utf-8')
    import re
    assert '<Cite' not in report and not re.search(r'turn\d+(?:view|search|academia)', report)
    assert '[R02, R03, R04, R23]' in report
