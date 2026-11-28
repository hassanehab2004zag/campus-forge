"""Unified diffs between a device's running config and the rendered intent."""

from __future__ import annotations

import difflib


def config_diff(running: str, desired_lines: list[str], device: str) -> str:
    desired = "\n".join(desired_lines) + "\n"
    diff = difflib.unified_diff(
        running.splitlines(keepends=True),
        desired.splitlines(keepends=True),
        fromfile=f"{device} (running)",
        tofile=f"{device} (intent)",
        n=2,
    )
    return "".join(diff)
