from __future__ import annotations

from pathlib import Path

import pytest

from campus_forge.models import Site


@pytest.fixture()
def site(tmp_path: Path) -> Site:
    return Site.model_validate(
        {
            "devices": [
                {
                    "name": "sw1",
                    "host": "192.0.2.11",
                    "backend": "mock",
                    "running_config_path": str(tmp_path / "sw1.cfg"),
                },
                {
                    "name": "sw2",
                    "host": "192.0.2.12",
                    "backend": "mock",
                    "running_config_path": str(tmp_path / "sw2.cfg"),
                },
            ],
            "vtp": {"mode": "server", "domain": "HQ", "version": 2},
            "vlans": [{"id": 10, "name": "USERS"}, {"id": 20, "name": "VOICE"}],
            "stp": {"mode": "rapid-pvst", "priorities": [{"vlan": 10, "priority": 4096}]},
            "access_ports": [{"interface": "Gi1/0/1", "vlan": 10}],
            "trunks": [{"interface": "Gi1/0/48", "allowed_vlans": "10,20", "native_vlan": 99}],
            "port_channels": [
                {
                    "id": 1,
                    "interfaces": ["Gi1/0/45", "Gi1/0/46"],
                    "mode": "active",
                    "trunk": {"interface": "Po1", "allowed_vlans": "10,20"},
                }
            ],
            "hsrp": [
                {
                    "interface": "Vlan10",
                    "group": 10,
                    "vip": "10.0.10.1",
                    "priority": 110,
                    "interface_ip": "10.0.10.2 255.255.255.0",
                }
            ],
        }
    )
