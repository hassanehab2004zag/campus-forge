from __future__ import annotations

import pytest
from pydantic import ValidationError

from campus_forge.models import Device, Site, StpVlanPriority, Vlan


def test_vlan_bounds() -> None:
    with pytest.raises(ValidationError):
        Vlan(id=0, name="X")
    with pytest.raises(ValidationError):
        Vlan(id=5000, name="X")


def test_stp_priority_multiple_of_4096() -> None:
    assert StpVlanPriority(vlan=10, priority=8192).priority == 8192
    with pytest.raises(ValidationError):
        StpVlanPriority(vlan=10, priority=5000)


def test_device_defaults() -> None:
    d = Device(name="sw", host="192.0.2.1")
    assert d.port == 22
    assert d.backend == "netmiko"
    assert d.username_env == "CAMPUS_USERNAME"


def test_site_requires_devices() -> None:
    with pytest.raises(ValidationError):
        Site(devices=[])
