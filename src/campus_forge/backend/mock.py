"""File-backed mock device. Safe for labs, demos and CI: no network traffic at all.

The "running config" is a text file. Applying lines replaces the file with the
rendered desired config, and every operation is recorded to a command log next to it.
"""

from __future__ import annotations

from pathlib import Path

from .base import Backend, BackendError


class MockBackend(Backend):
    def __init__(self, running_config_path: str, command_log_path: str | None = None) -> None:
        self.path = Path(running_config_path)
        self.log_path = Path(command_log_path) if command_log_path else self.path.with_suffix(".log")
        self._desired: list[str] = []

    def get_running_config(self) -> str:
        if not self.path.exists():
            return ""
        return self.path.read_text(encoding="utf-8")

    def apply_config_lines(self, lines: list[str]) -> None:
        self._desired = list(lines)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        with self.log_path.open("a", encoding="utf-8") as fh:
            fh.write("=== apply ===\n" + "\n".join(lines) + "\n")

    def restore_config(self, config_text: str) -> None:
        if not self.path.parent.exists():
            raise BackendError(f"mock device directory missing: {self.path.parent}")
        self.path.write_text(config_text, encoding="utf-8")
        with self.log_path.open("a", encoding="utf-8") as fh:
            fh.write("=== restore ===\n")

    def close(self) -> None:
        return None
