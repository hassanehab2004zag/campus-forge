from __future__ import annotations

from campus_forge.diff import config_diff


def test_no_diff() -> None:
    assert config_diff("vlan 10\n", ["vlan 10"], "sw") == ""


def test_diff_shows_changes() -> None:
    out = config_diff("vlan 1\n", ["vlan 10"], "sw1")
    assert "-vlan 1" in out and "+vlan 10" in out
    assert "sw1 (running)" in out and "sw1 (intent)" in out
