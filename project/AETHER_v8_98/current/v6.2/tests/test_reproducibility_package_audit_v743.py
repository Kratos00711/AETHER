from aether_v6.reproducibility_package_audit_v743 import audit_reproducibility_package

def test_audit_reports_missing_roles_without_promoting_gates(tmp_path):
    (tmp_path/'requirements.txt').write_text('numpy\n')
    out=audit_reproducibility_package(tmp_path)
    assert out['gate_promotion_performed'] is False
    assert out['scientific_runs_performed'] is False
    assert 'confirmatory_test_seed_manifest' in out['missing_or_incomplete_roles']
    assert out['gate_status_snapshot']['G1']['status']=='NOT PASSED'
