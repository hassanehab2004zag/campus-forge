"""Device backends. 'mock' is for labs and demos; 'netmiko' talks to real devices over SSH."""


from typing import Any

from .base import Backend, BackendError
from .mock import MockBackend

__all__ = ["Backend", "BackendError", "MockBackend", "get_backend"]


def get_backend(name: str, **kwargs: Any) -> Backend:
    if name == "mock":
        return MockBackend(**kwargs)
    if name == "netmiko":
        from .netmiko import NetmikoBackend

        return NetmikoBackend(**kwargs)
    raise BackendError(f"unknown backend: {name!r} (expected 'mock' or 'netmiko')")
