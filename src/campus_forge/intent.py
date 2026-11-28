"""Load and validate a YAML intent file into a Site model."""

from __future__ import annotations

import os
from pathlib import Path

import yaml

from .models import Site


class IntentError(Exception):
    """Raised when the intent file is missing, malformed, or invalid."""


def load_intent(path: str | Path) -> Site:
    p = Path(path)
    if not p.exists():
        raise IntentError(f"intent file not found: {p}")
    try:
        data = yaml.safe_load(p.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise IntentError(f"invalid YAML in {p}: {exc}") from exc
    if not isinstance(data, dict):
        raise IntentError(f"intent file {p} must contain a YAML mapping at the top level")
    try:
        return Site.model_validate(data)
    except ValueError as exc:
        raise IntentError(f"intent file {p} failed validation:\n{exc}") from exc


def resolve_env(var_name: str, *, required: bool = True) -> str | None:
    """Read a secret from the environment. Never log the returned value."""
    value = os.environ.get(var_name)
    if required and not value:
        raise IntentError(f"environment variable {var_name} is not set (it holds a device secret)")
    return value
