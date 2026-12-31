import csv, re, tomllib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def test_full_lock_has_exact_pins_and_no_python311_file():
    lock=(ROOT/'requirements-py313.lock').read_text().splitlines()
    pins=[x for x in lock if x.strip() and not x.lstrip().startswith('#')]
    assert len(pins)>=25
    assert all(re.fullmatch(r'[A-Za-z0-9_.-]+==[^;]+',x) for x in pins)
    assert not (ROOT/'requirements-py311.txt').exists()
def test_direct_dependencies_are_pinned_in_environment_lock():
    pyproject=tomllib.loads((ROOT/'pyproject.toml').read_text())
    lock=(ROOT/'requirements-py313.lock').read_text().lower()
    deps=pyproject['project']['dependencies']+pyproject['project']['optional-dependencies']['dev']
    for dep in deps:
        name=re.split(r'[<>=!~; ]',dep)[0].lower().replace('_','-')
        assert re.search(rf'^{re.escape(name)}==',lock,re.M), name
def test_ci_runs_requested_python_and_checks():
    ci=(ROOT/'.github/workflows/tests.yml').read_text()
    assert "python-version: '3.13.5'" in ci
    for command in ['pip check','pytest -q','scripts/check_phase0.py','scripts/check_runtime_lock.py']:
        assert command in ci
def test_opml_well_formed_and_has_rss_feeds():
    import xml.etree.ElementTree as ET
    root=ET.parse(ROOT/'novelty/TRIAGE_arxiv_feeds.opml').getroot()
    assert len(root.findall('.//outline[@type="rss"]'))>=8
