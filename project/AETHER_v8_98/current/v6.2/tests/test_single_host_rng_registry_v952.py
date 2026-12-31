from __future__ import annotations
import os
from pathlib import Path
import pytest

from aether_v6.single_host_rng_registry_v952 import single_host_registry_path


@pytest.mark.skipif(os.name != "nt", reason="single-host production path is Windows-specific")
def test_canonical_registry_is_under_user_local_app_data(tmp_path):
    path = single_host_registry_path(local_app_data=tmp_path)
    assert path == (tmp_path.resolve() / "AETHER" / "RNGRegistry" / "handoffs.sqlite3")


@pytest.mark.skipif(os.name != "nt", reason="single-host production path is Windows-specific")
def test_unc_registry_root_is_rejected():
    with pytest.raises(ValueError, match="local Windows volume"):
        single_host_registry_path(local_app_data=r"\\server\share\profile")


def test_non_windows_fails_closed():
    if os.name == "nt":
        pytest.skip("Windows-specific contract")
    with pytest.raises(OSError, match="requires Windows"):
        single_host_registry_path(local_app_data=Path("/tmp/aether"))
