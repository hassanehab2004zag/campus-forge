from __future__ import annotations

from pathlib import Path

import pytest

from campus_forge.backend import BackendError
from campus_forge.runner import backup_only, rollback, run


def test_preview_then_apply_then_idempotent(site, tmp_path: Path) -> None:  # type: ignore[no-untyped-def]
    preview = run(site, apply_changes=False, data_dir=tmp_path / "data")
    assert all(d.status == "planned" for d in preview.devices)
    assert all(d.diff for d in preview.devices)
    assert preview.ok

    applied = run(site, apply_changes=True, data_dir=tmp_path / "data")
    assert all(d.status == "verified" for d in applied.devices)
    assert all(d.backup_path for d in applied.devices)

    again = run(site, apply_changes=True, data_dir=tmp_path / "data")
    assert all(d.status == "up-to-date" for d in again.devices)

    runs = list((tmp_path / "data" / "runs").glob("*.json"))
    assert len(runs) == 3


def test_failure_does_not_stop_other_devices(site, tmp_path: Path) -> None:  # type: ignore[no-untyped-def]
    site.devices[0].running_config_path = None  # mock backend misconfigured
    record = run(site, apply_changes=False, data_dir=tmp_path / "data")
    assert record.devices[0].status == "failed"
    assert record.devices[1].status == "planned"
    assert not record.ok


def test_backup_only(site, tmp_path: Path) -> None:  # type: ignore[no-untyped-def]
    record = backup_only(site, data_dir=tmp_path / "data")
    assert all(d.status == "verified" for d in record.devices)
    assert all(Path(d.backup_path).exists() for d in record.devices if d.backup_path)


def test_rollback_restores_previous(site, tmp_path: Path) -> None:  # type: ignore[no-untyped-def]
    cfg = tmp_path / "sw1.cfg"
    cfg.write_text("vlan 1\n name DEFAULT\n", encoding="utf-8")
    run(site, apply_changes=True, data_dir=tmp_path / "data")
    assert "vlan 10" in cfg.read_text(encoding="utf-8")
    record = rollback(site, device_name="sw1", data_dir=tmp_path / "data")
    assert record.devices[0].status == "rolled-back"
    assert cfg.read_text(encoding="utf-8") == "vlan 1\n name DEFAULT\n"


def test_rollback_unknown_device(site, tmp_path: Path) -> None:  # type: ignore[no-untyped-def]
    with pytest.raises(BackendError, match="not in the intent"):
        rollback(site, device_name="nope", data_dir=tmp_path / "data")


def test_rollback_without_backups(site, tmp_path: Path) -> None:  # type: ignore[no-untyped-def]
    with pytest.raises(BackendError, match="no backups"):
        rollback(site, device_name="sw1", data_dir=tmp_path / "data")
