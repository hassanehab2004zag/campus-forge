"""Pydantic models for the campus intent file."""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, Field, field_validator


class VtpMode(StrEnum):
    SERVER = "server"
    CLIENT = "client"
    TRANSPARENT = "transparent"
    OFF = "off"


class StpMode(StrEnum):
    PVST = "pvst"
    RAPID_PVST = "rapid-pvst"
    MST = "mst"


class LacpMode(StrEnum):
    ACTIVE = "active"
    PASSIVE = "passive"


class Vlan(BaseModel):
    id: int = Field(ge=1, le=4094)
    name: str = Field(min_length=1, max_length=32)


class VtpConfig(BaseModel):
    mode: VtpMode = VtpMode.TRANSPARENT
    domain: str | None = None
    password_env: str | None = None  # name of env var holding the VTP password, never the password itself
    version: int = Field(default=2, ge=1, le=3)


class StpVlanPriority(BaseModel):
    vlan: int = Field(ge=1, le=4094)
    priority: int = Field(ge=0, le=61440)

    @field_validator("priority")
    @classmethod
    def multiple_of_4096(cls, v: int) -> int:
        if v % 4096 != 0:
            raise ValueError("STP priority must be a multiple of 4096")
        return v


class StpConfig(BaseModel):
    mode: StpMode = StpMode.RAPID_PVST
    priorities: list[StpVlanPriority] = []
    portfast_default: bool = False


class AccessPort(BaseModel):
    interface: str
    vlan: int = Field(ge=1, le=4094)
    description: str | None = None
    portfast: bool = True


class TrunkPort(BaseModel):
    interface: str
    allowed_vlans: str = "all"  # e.g. "10,20,30" or "all"
    native_vlan: int | None = Field(default=None, ge=1, le=4094)
    description: str | None = None


class HsrpGroup(BaseModel):
    interface: str
    group: int = Field(ge=0, le=4095)
    vip: str
    priority: int = Field(default=100, ge=0, le=255)
    preempt: bool = True
    interface_ip: str | None = None  # SVI address, e.g. "10.0.10.2 255.255.255.0"


class PortChannel(BaseModel):
    id: int = Field(ge=1, le=255)
    interfaces: list[str] = Field(min_length=1)
    mode: LacpMode = LacpMode.ACTIVE
    trunk: TrunkPort | None = None  # trunk settings applied to the port-channel
    description: str | None = None


class Device(BaseModel):
    """A managed switch/router. Secrets are referenced by env var name only."""

    name: str
    host: str
    vendor: str = "cisco_ios"
    port: int = 22
    username_env: str = "CAMPUS_USERNAME"
    password_env: str = "CAMPUS_PASSWORD"
    enable_env: str | None = None
    backend: str = "netmiko"  # netmiko | mock
    running_config_path: str | None = None  # mock backend: file holding the "running" config


class Site(BaseModel):
    """The whole intent: shared features + the devices they apply to."""

    devices: list[Device] = Field(min_length=1)
    vlans: list[Vlan] = []
    vtp: VtpConfig | None = None
    stp: StpConfig | None = None
    access_ports: list[AccessPort] = []
    trunks: list[TrunkPort] = []
    hsrp: list[HsrpGroup] = []
    port_channels: list[PortChannel] = []
    device_overrides: dict[str, dict[str, list[dict[str, str]]]] = {}
