from __future__ import annotations

from pathlib import Path

import pytest

from campus_forge.cli import main


def _intent_file(site, tmp_path: Path) -> Path:  # type: ignore[no-untyped-def]
    import yaml

    data = site.model_dump(mode="json")
    for dev in data["devices"]:
        dev["running_config_path"] = str(tmp_path / f"{dev['name']}.cfg")
    path = tmp_path / "intent.yaml"
    path.write_text(yaml.safe_dump(data), encoding="utf-8")
    return path


def test_preview(site, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    intent = _intent_file(site, tmp_path)
    rc = main(["--data-dir", str(tmp_path / "d"), "preview", "-i", str(intent)])
    assert rc == 0
    out = capsys.readouterr().out
    assert "[planned] sw1" in out and "vlan 10" in out


def test_apply_dry_run_then_real(site, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    intent = _intent_file(site, tmp_path)
    capsys.readouterr()
    rc = main(["--data-dir", str(tmp_path / "d"), "apply", "-i", str(intent)])
    assert rc == 0
    assert "dry-run" in capsys.readouterr().out
    rc = main(
        ["--data-dir", str(tmp_path / "d"), "apply", "-i", str(intent), "--apply",
         "-o", str(tmp_path / "r.html"), "--lang", "ar"]
    )
    assert rc == 0
    out = capsys.readouterr().out
    assert "[verified] sw1" in out and "report written" in out
    assert "تقرير" in (tmp_path / "r.html").read_text(encoding="utf-8")


def test_backup_and_rollback(site, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    intent = _intent_file(site, tmp_path)
    capsys.readouterr()
    assert main(["--data-dir", str(tmp_path / "d"), "backup", "-i", str(intent)]) == 0
    assert main(["--data-dir", str(tmp_path / "d"), "apply", "-i", str(intent), "--apply"]) == 0
    assert main(["--data-dir", str(tmp_path / "d"), "rollback", "-i", str(intent), "--device", "sw1"]) == 0
    assert "rolled-back" in capsys.readouterr().out


def test_bad_intent_exit_code(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    rc = main(["preview", "-i", str(tmp_path / "missing.yaml")])
    assert rc == 2
    assert "intent error" in capsys.readouterr().err


def test_report_command(site, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    intent = _intent_file(site, tmp_path)
    capsys.readouterr()
    data = tmp_path / "d"
    assert main(["--data-dir", str(data), "apply", "-i", str(intent), "--apply"]) == 0
    run_file = sorted((data / "runs").glob("*.json"))[-1]
    rc = main(["report", "--run", str(run_file), "-o", str(tmp_path / "out.html")])
    assert rc == 0
    assert (tmp_path / "out.html").exists()


def test_demo(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    rc = main(["--data-dir", str(tmp_path / "demo"), "demo"])
    assert rc == 0
    out = capsys.readouterr().out
    assert "preview" in out and "apply" in out and "idempotency check: up-to-date" in out
    assert (tmp_path / "demo" / "report.html").exists()
