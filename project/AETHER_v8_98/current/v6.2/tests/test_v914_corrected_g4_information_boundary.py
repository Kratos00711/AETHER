"""Regression tests for the corrected Track B G4 public-information boundary.

These tests import pure policy/value helpers only. They never call the G4
runner, its entropy-based seed allocation, or its on-disk result writer.
"""
import importlib.util
import inspect
import ast
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
G4_PATH = ROOT / "publication" / "v9_13_independent_scientific_audit" / "run_corrected_g4.py"
SPEC = importlib.util.spec_from_file_location("corrected_g4_audit_target", G4_PATH)
G4 = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(G4)


def test_g4_policy_choice_depends_only_on_public_screen():
    public_screen = (True, False, True, False)
    params = list(inspect.signature(G4.choices).parameters)
    assert params == ["pos", "w"]
    selected = G4.choices(public_screen, 0.5)
    # Latent worlds affect realized reward, not the action chosen from `pos`.
    all_high = (True, True, True, True)
    all_low = (False, False, False, False)
    assert G4.ret(all_high, selected) != G4.ret(all_low, selected)


def test_g4_public_value_and_allocation_are_independent_of_latent_world():
    assert list(inspect.signature(G4.bellman).parameters) == ["pos"]
    for function in (G4.bellman, G4.choices):
        tree = ast.parse(inspect.getsource(function))
        names = {node.id.lower() for node in ast.walk(tree) if isinstance(node, ast.Name)}
        assert not (names & {"high", "latent", "latent_quality", "true_quality"})
