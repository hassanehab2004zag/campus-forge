from __future__ import annotations

from pathlib import Path

from campus_forge.report import render_report, write_report
from campus_forge.runner import run


def test_report_en(site, tmp_path: Path) -> None:  # type: ignore[no-untyped-def]
    record = run(site, apply_changes=True, data_dir=tmp_path / "data")
    html = render_report(record, lang="en")
    assert "Campus Forge Change Report" in html
    assert "applied and verified" in html
    assert 'dir="ltr"' in html


def test_report_ar_rtl(site, tmp_path: Path) -> None:  # type: ignore[no-untyped-def]
    record = run(site, apply_changes=True, data_dir=tmp_path / "data")
    html = render_report(record, lang="ar")
    assert "تقرير تغييرات Campus Forge" in html
    assert 'dir="rtl"' in html
    assert "اتطبق واتأكدنا" in html


def test_write_report(site, tmp_path: Path) -> None:  # type: ignore[no-untyped-def]
    record = run(site, apply_changes=False, data_dir=tmp_path / "data")
    out = write_report(record, tmp_path / "r.html")
    assert out.exists() and "Dry run" in out.read_text(encoding="utf-8")
