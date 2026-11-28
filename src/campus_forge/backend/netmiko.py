"""Netmiko SSH backend for real lab devices. Netmiko is imported lazily so the
tool installs and runs everywhere without it (mock backend, rendering, reports).
"""

from __future__ import annotations

from typing import Any

from .base import Backend, BackendError


class NetmikoBackend(Backend):
    def __init__(
        self,
        host: str,
        username: str,
        password: str,
        device_type: str = "cisco_ios",
        port: int = 22,
        enable_password: str | None = None,
    ) -> None:
        try:
            from netmiko import ConnectHandler  # type: ignore[import-not-found]
        except ImportError as exc:
            raise BackendError(
                "the 'netmiko' backend needs the optional dependency: pip install 'campus-forge[device]'"
            ) from exc
        params: dict[str, Any] = {
            "device_type": device_type,
            "host": host,
            "username": username,
            "password": password,
            "port": port,
        }
        if enable_password:
            params["secret"] = enable_password
        try:
            self._conn = ConnectHandler(**params)
            if enable_password:
                self._conn.enable()
        except Exception as exc:
            raise BackendError(f"cannot connect to {host}: {exc}") from exc

    def get_running_config(self) -> str:
        return str(self._conn.send_command("show running-config"))

    def apply_config_lines(self, lines: list[str]) -> None:
        self._conn.send_config_set(lines)

    def restore_config(self, config_text: str) -> None:
        # Best effort: replay the saved config lines. A production-grade rollback
        # uses 'configure replace' with an archive; that is out of scope for a lab tool.
        lines = [ln for ln in config_text.splitlines() if ln.strip() and not ln.strip().startswith("!")]
        self._conn.send_config_set(lines)

    def close(self) -> None:
        self._conn.disconnect()
