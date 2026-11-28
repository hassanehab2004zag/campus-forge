"""Render a Site intent into per-device Cisco IOS configuration."""

from __future__ import annotations

from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined

from .intent import resolve_env
from .models import Site

TEMPLATE_DIR = Path(__file__).parent / "templates" / "ios"
RENDER_ORDER = ["vtp", "vlans", "stp", "access", "trunk", "portchannel", "hsrp"]


class RenderError(Exception):
    """Raised when the intent cannot be rendered into device configuration."""


def _env() -> Environment:
    return Environment(
        loader=FileSystemLoader(str(TEMPLATE_DIR)),
        undefined=StrictUndefined,
        keep_trailing_newline=True,
        autoescape=False,
    )


def render_device(site: Site, device_name: str) -> list[str]:
    """Render the full config command list for one device, in a safe order."""
    env = _env()
    vtp_password = None
    if site.vtp and site.vtp.password_env:
        vtp_password = resolve_env(site.vtp.password_env)
    ctx = {
        "vtp": site.vtp,
        "vtp_password": vtp_password,
        "vlans": site.vlans,
        "stp": site.stp,
        "access_ports": site.access_ports,
        "trunks": site.trunks,
        "hsrp": site.hsrp,
        "port_channels": site.port_channels,
    }
    lines: list[str] = []
    for name in RENDER_ORDER:
        if name == "vtp" and site.vtp is None:
            continue
        if name == "stp" and site.stp is None:
            continue
        if not ctx["vlans"] and name == "vlans":
            continue
        if not ctx["access_ports"] and name == "access":
            continue
        if not ctx["trunks"] and name == "trunk":
            continue
        if not ctx["hsrp"] and name == "hsrp":
            continue
        if not ctx["port_channels"] and name == "portchannel":
            continue
        try:
            text = env.get_template(f"{name}.j2").render(**ctx)
        except Exception as exc:  # jinja raises several subclasses; report uniformly
            raise RenderError(f"failed rendering {name}.j2 for {device_name}: {exc}") from exc
        for raw in text.splitlines():
            stripped = raw.rstrip()
            if stripped.strip():
                lines.append(stripped)
    return lines
