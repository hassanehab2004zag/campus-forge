"""Plan, apply, verify and roll back intent-driven config changes."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from pathlib import Path

from pydantic import BaseModel

from .backend import Backend, BackendError, get_backend
from .diff import config_diff
from .intent import resolve_env
from .models import Device, Site
from .render import render_device


class DeviceRun(BaseModel):
    device: str
    host: str
    backend: str
    status: str  # planned | up-to-date | applied | verified | failed | rolled-back
    commands: int = 0
    diff: str = ""
    backup_path: str | None = None
    error: str | None = None


class RunRecord(BaseModel):
    started_at: str
    mode: str  # preview | apply | rollback | backup
    devices: list[DeviceRun]

    @property
    def ok(self) -> bool:
        return all(d.status != "failed" for d in self.devices)


def _timestamp() -> str:
    return datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")


def _connect(device: Device) -> Backend:
    if device.backend == "mock":
        if not device.running_config_path:
            raise BackendError(f"device {device.name}: mock backend needs running_config_path")
        return get_backend("mock", running_config_path=device.running_config_path)
    username = resolve_env(device.username_env)
    password = resolve_env(device.password_env)
    enable = resolve_env(device.enable_env, required=False) if device.enable_env else None
    return get_backend(
        "netmiko",
        host=device.host,
        username=username,
        password=password,
        device_type=device.vendor,
        port=device.port,
        enable_password=enable,
    )


def run(site: Site, *, apply_changes: bool, data_dir: str | Path) -> RunRecord:
    """Render every device, diff against its running config, and optionally apply."""
    data = Path(data_dir)
    backups = data / "backups"
    runs = data / "runs"
    runs.mkdir(parents=True, exist_ok=True)
    record = RunRecord(started_at=_timestamp(), mode="apply" if apply_changes else "preview", devices=[])
    for device in site.devices:
        entry = DeviceRun(device=device.name, host=device.host, backend=device.backend, status="planned")
        record.devices.append(entry)
        backend = None
        try:
            lines = render_device(site, device.name)
            entry.commands = len(lines)
            backend = _connect(device)
            running = backend.get_running_config()
            entry.diff = config_diff(running, lines, device.name)
            if not apply_changes:
                entry.status = "planned" if entry.diff else "up-to-date"
                continue
            if not entry.diff:
                entry.status = "up-to-date"
                continue
            backups.mkdir(parents=True, exist_ok=True)
            backup_file = backups / f"{device.name}-{record.started_at}.cfg"
            backup_file.write_text(running, encoding="utf-8")
            entry.backup_path = str(backup_file)
            backend.apply_config_lines(lines)
            verify = backend.get_running_config()
            entry.status = "verified" if not config_diff(verify, lines, device.name) else "applied"
        except Exception as exc:
            entry.status = "failed"
            entry.error = str(exc)
        finally:
            if backend is not None:
                backend.close()
    (runs / f"{record.started_at}-{uuid.uuid4().hex[:6]}.json").write_text(
        record.model_dump_json(indent=2), encoding="utf-8"
    )
    return record


def backup_only(site: Site, *, data_dir: str | Path) -> RunRecord:
    data = Path(data_dir)
    backups = data / "backups"
    backups.mkdir(parents=True, exist_ok=True)
    ts = _timestamp()
    record = RunRecord(started_at=ts, mode="backup", devices=[])
    for device in site.devices:
        entry = DeviceRun(device=device.name, host=device.host, backend=device.backend, status="planned")
        record.devices.append(entry)
        backend = None
        try:
            backend = _connect(device)
            running = backend.get_running_config()
            path = backups / f"{device.name}-{ts}.cfg"
            path.write_text(running, encoding="utf-8")
            entry.backup_path = str(path)
            entry.status = "verified"
        except Exception as exc:
            entry.status = "failed"
            entry.error = str(exc)
        finally:
            if backend is not None:
                backend.close()
    return record


def rollback(
    site: Site, *, device_name: str, data_dir: str | Path, backup_file: str | Path | None = None
) -> RunRecord:
    data = Path(data_dir)
    backups = data / "backups"
    device = next((d for d in site.devices if d.name == device_name), None)
    if device is None:
        raise BackendError(f"device {device_name!r} is not in the intent file")
    chosen: Path | None = Path(backup_file) if backup_file else None
    if chosen is None:
        candidates = sorted(backups.glob(f"{device_name}-*.cfg"))
        if not candidates:
            raise BackendError(f"no backups found for {device_name} in {backups}")
        chosen = candidates[-1]
    if not chosen.exists():
        raise BackendError(f"backup file not found: {chosen}")
    record = RunRecord(started_at=_timestamp(), mode="rollback", devices=[])
    entry = DeviceRun(device=device.name, host=device.host, backend=device.backend, status="planned")
    record.devices.append(entry)
    backend = None
    try:
        backend = _connect(device)
        backend.restore_config(chosen.read_text(encoding="utf-8"))
        entry.backup_path = str(chosen)
        entry.status = "rolled-back"
    except Exception as exc:
        entry.status = "failed"
        entry.error = str(exc)
    finally:
        if backend is not None:
            backend.close()
    return record
