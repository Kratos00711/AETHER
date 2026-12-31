from aether_v6.comparator_fidelity_v741 import fidelity_registry, validate_fidelity_registry

def test_registry_covers_required_comparator_families_and_limits_claims():
    registry=fidelity_registry()
    ids=validate_fidelity_registry(registry)
    assert set(ids)=={'bmps','dynamic_voc','ids','vids','kg','bamcp'}
    by_id={x['method_id']:x for x in registry['findings']}
    assert 'not a general' in by_id['dynamic_voc']['material_deviations'][0]
    assert 'full reproduction' in by_id['bamcp']['blocked_claim']
    assert 'Monte Carlo' in ' '.join(by_id['ids']['material_deviations'])
