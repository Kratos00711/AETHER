import csv
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def rows():
    with (ROOT/'novelty/claim_chart.csv').open(encoding='utf-8',newline='') as f: return list(csv.DictReader(f))
def test_six_claims_have_exactly_five_distinct_main_text_reviewed_sources():
    data=rows()
    assert {r['claim_id'] for r in data} == {f'C{i}' for i in range(1,7)}
    for cid in [f'C{i}' for i in range(1,7)]:
        subset=[r for r in data if r['claim_id']==cid]
        assert len({r['reference_id'] for r in subset}) == 5
        assert all(r['inspection_status']=='full_text_main_body_reviewed' for r in subset)
        assert all(r['source_sections_reviewed'].strip() for r in subset)
def test_verdicts_are_bounded_and_never_claim_no_match():
    assert all(r['verdict'] in {'OVERLAP','PARTIAL'} for r in rows())
def test_all_chart_refs_are_in_library_and_reading_log():
    lib=(ROOT/'novelty/reference_library.md').read_text(encoding='utf-8')
    log=(ROOT/'novelty/reading_log.md').read_text(encoding='utf-8')
    for r in rows():
        assert f"| {r['reference_id']} |" in lib
        assert f"| {r['reference_id']} " in log
def test_claim_chart_dates_are_valid_iso_dates():
    from datetime import date
    for r in rows(): date.fromisoformat(r['date_checked'])
def test_search_log_is_detailed_without_fabricated_counts():
    with (ROOT/'novelty/search_log.csv').open(encoding='utf-8',newline='') as f: srows=list(csv.DictReader(f))
    assert len(srows)>=25
    assert all(r['screening_note'].strip() for r in srows)
    assert any('not an authenticated' in r['screening_note'].lower() for r in srows)
def test_reference_bibliography_has_primary_links_and_new_2026_status():
    lib=(ROOT/'novelty/reference_library.md').read_text(encoding='utf-8')
    for rid in ['R23','R24']:
        assert f'| {rid} |' in lib
    assert 'Artificial Intelligence 350' in lib
    assert '10.1109/CDC40024.2019.9030099' in lib
def test_alert_and_reviewer_preparation_exist():
    assert (ROOT/'novelty/TRIAGE_arxiv_feeds.opml').is_file()
    assert (ROOT/'novelty/red_team_request_template.md').is_file()
