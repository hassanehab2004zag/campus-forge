from __future__ import annotations

from campus_forge.models import Site
from campus_forge.render import render_device


def test_full_render_order(site: Site) -> None:
    lines = render_device(site, "sw1")
    joined = "\n".join(lines)
    assert "vtp domain HQ" in joined
    assert "vlan 10" in joined and "name USERS" in joined
    assert "spanning-tree mode rapid-pvst" in joined
    assert "switchport access vlan 10" in joined
    assert "switchport trunk allowed vlan 10,20" in joined
    assert "channel-group 1 mode active" in joined
    assert "interface Port-channel1" in joined
    assert "standby 10 ip 10.0.10.1" in joined
    # order: vtp before vlans before interfaces
    assert joined.index("vtp domain") < joined.index("vlan 10") < joined.index("interface Gi1/0/1")


def test_minimal_site_renders_empty() -> None:
    site = Site.model_validate({"devices": [{"name": "sw", "host": "192.0.2.1", "backend": "mock"}]})
    assert render_device(site, "sw") == []


def test_vtp_password_from_env(site: Site, monkeypatch) -> None:  # type: ignore[no-untyped-def]
    assert site.vtp is not None
    site.vtp.password_env = "VTP_PW"
    monkeypatch.setenv("VTP_PW", "pw123")
    lines = render_device(site, "sw1")
    assert "vtp password pw123" in lines


def test_trunk_all_vlans_omits_allowed(site: Site) -> None:
    site.trunks[0].allowed_vlans = "all"
    lines = render_device(site, "sw1")
    joined = "\n".join(lines)
    assert "switchport mode trunk" in joined
    assert "allowed vlan all" not in joined
