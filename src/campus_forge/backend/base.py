"""Backend interface."""

from __future__ import annotations

from abc import ABC, abstractmethod


class BackendError(Exception):
    """Raised when a backend cannot reach or drive a device."""


class Backend(ABC):
    @abstractmethod
    def get_running_config(self) -> str:
        """Return the device's current configuration as text."""

    @abstractmethod
    def apply_config_lines(self, lines: list[str]) -> None:
        """Push configuration lines to the device."""

    @abstractmethod
    def restore_config(self, config_text: str) -> None:
        """Best-effort rollback to a previously saved configuration."""

    @abstractmethod
    def close(self) -> None: ...
