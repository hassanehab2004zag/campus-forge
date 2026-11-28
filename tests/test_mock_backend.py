from __future__ import annotations

from pathlib import Path

import pytest

from campus_forge.backend import BackendError, MockBackend, get_backend


def test_mock_roundtrip(tmp_path: Path) -> None:
    cfg = tmp_path / "sw.cfg"
    b = MockBackend(str(cfg))
    assert b.get_running_config() == ""
    b.apply_config_lines(["vlan 10", " name USERS"])
    assert "vlan 10" in b.get_running_config()
    b.restore_config("vlan 1\n")
    assert b.get_running_config() == "vlan 1\n"
    b.close()
    assert "apply" in (tmp_path / "sw.log").read_text(encoding="utf-8")


def test_mock_restore_missing_dir(tmp_path: Path) -> None:
    b = MockBackend(str(tmp_path / "sub" / "dir" / "sw.cfg"))
    with pytest.raises(BackendError):
        b.restore_config("x")


def test_unknown_backend() -> None:
    with pytest.raises(BackendError, match="unknown backend"):
        get_backend("cisco-telnet")
