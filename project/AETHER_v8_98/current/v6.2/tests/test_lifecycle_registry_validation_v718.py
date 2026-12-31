import pytest

from aether_v6.comparator_eligibility_v714 import (
    LIFECYCLE_COVERAGE, validate_lifecycle_registry,
)
from aether_v6.isolated_family_runner_v706 import FAMILY_ADAPTERS


def test_lifecycle_registry_matches_actual_adapter_registry():
    validated = validate_lifecycle_registry(FAMILY_ADAPTERS)
    assert validated == tuple(sorted(FAMILY_ADAPTERS))


def test_lifecycle_registry_rejects_unregistered_adapter_family():
    adapters = dict(FAMILY_ADAPTERS)
    adapters["new_unclassified_family"] = ("module", "callable")
    with pytest.raises(ValueError, match="lifecycle registry mismatch"):
        validate_lifecycle_registry(adapters)


def test_lifecycle_registry_rejects_stale_family_declaration(monkeypatch):
    monkeypatch.setitem(LIFECYCLE_COVERAGE, "stale_family", {
        "scope": "unknown", "required_phases": ("run",), "optional_phases": (),
    })
    with pytest.raises(ValueError, match="lifecycle registry mismatch"):
        validate_lifecycle_registry(FAMILY_ADAPTERS)


def test_lifecycle_registry_rejects_duplicate_or_overlapping_phases(monkeypatch):
    monkeypatch.setitem(LIFECYCLE_COVERAGE, "bandit", {
        "scope": "decision_episode",
        "required_phases": ("setup", "setup"),
        "optional_phases": ("setup",),
    })
    with pytest.raises(ValueError, match="duplicate phases"):
        validate_lifecycle_registry(FAMILY_ADAPTERS)
