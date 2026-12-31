import pytest
from aether_v6.bayes_rl_bbrl_native_conformance_v811 import (
    build_native_cli_argv, build_native_conformance_plan, validate_sboss_parser_separation,
)

def test_sboss_delta_and_C_sentinel_contract():
    r=validate_sboss_parser_separation({"delta":0.137,"C":11.0})
    assert r["valid"] and r["fixture_only"]
    assert r["upstream_parser_verified"] is False

def test_sboss_cross_wiring_is_detected():
    with pytest.raises(ValueError):
        validate_sboss_parser_separation({"delta":11.0,"C":11.0})

def test_plan_blocks_without_commit_pinned_source():
    r=build_native_conformance_plan(source_audit={"source_snapshot_verified":False})
    assert r["status"]=="blocked"
    assert not r["execution_authorized"]

def test_cli_mapping_refuses_unverified_source():
    with pytest.raises(PermissionError):
        build_native_cli_argv(executable="BBRL-DDS",method="SBOSS",
            parameters={"delta":0.137,"C":11.0},option_map={"delta":"--delta","C":"--C"},
            source_verified=False)

def test_cli_mapping_requires_explicit_option_map():
    with pytest.raises(ValueError):
        build_native_cli_argv(executable="BBRL-DDS",method="SBOSS",
            parameters={"delta":0.137},option_map={},source_verified=True)
