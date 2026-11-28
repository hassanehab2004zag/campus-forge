"""Render an HTML change report (EN/AR, RTL-aware) from a RunRecord."""

from __future__ import annotations

from pathlib import Path

from jinja2 import Environment, StrictUndefined

from .i18n import STRINGS
from .runner import RunRecord

STATUS_COLORS = {
    "planned": "yellow",
    "up-to-date": "gray",
    "applied": "blue",
    "verified": "green",
    "failed": "red",
    "rolled-back": "yellow",
}


def render_report(run: RunRecord, *, lang: str = "en") -> str:
    t = STRINGS[lang]
    changed = sum(1 for d in run.devices if d.status in {"applied", "verified", "rolled-back"})
    failed = sum(1 for d in run.devices if d.status == "failed")
    env = Environment(undefined=StrictUndefined, autoescape=True)
    env.filters["status_color"] = lambda s: STATUS_COLORS.get(str(s), "gray")
    template = env.from_string(Path(__file__).with_name("report_template.html").read_text(encoding="utf-8"))
    return template.render(
        run=run,
        t=t,
        lang=lang,
        mode_label=t[f"mode_{run.mode}"],
        summary=t["summary"].format(applied=changed, total=len(run.devices), failed=failed),
        status_label=lambda s: t[f"status_{s}"],
    )


def write_report(run: RunRecord, out: str | Path, *, lang: str = "en") -> Path:
    path = Path(out)
    path.write_text(render_report(run, lang=lang), encoding="utf-8")
    return path
