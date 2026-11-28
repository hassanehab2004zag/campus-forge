"""Command line interface for Campus Forge."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .intent import IntentError, load_intent
from .report import write_report
from .runner import RunRecord, backup_only, rollback, run


def _print_run(record: RunRecord) -> None:
    for d in record.devices:
        line = f"[{d.status}] {d.device} ({d.host}) - {d.commands} config lines"
        if d.backup_path:
            line += f" - backup: {d.backup_path}"
        print(line)
        if d.error:
            print(f"  error: {d.error}")
        if d.diff and record.mode in {"preview", "apply"}:
            print(d.diff)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="campus-forge",
        description=(
            "Campus LAN automation from one YAML intent file "
            "(VLANs, trunks, VTP, HSRP, LACP, STP). Lab tool."
        ),
    )
    p.add_argument("--data-dir", default="campus-data", help="where backups and run records are stored")
    sub = p.add_subparsers(dest="command", required=True)

    def with_intent(sp: argparse.ArgumentParser) -> None:
        sp.add_argument("-i", "--intent", required=True, help="path to the YAML intent file")

    sub.add_parser("preview", help="render and diff only; pushes nothing (default safe mode)")
    with_intent(sub.choices["preview"])

    ap = sub.add_parser("apply", help="push the rendered config (dry-run unless --apply is given)")
    with_intent(ap)
    ap.add_argument("--apply", action="store_true", help="actually push changes (default is a dry-run)")
    ap.add_argument("-o", "--report", help="also write an HTML report to this path")
    ap.add_argument("--lang", choices=["en", "ar"], default="en", help="report language")

    df = sub.add_parser("diff", help="print the running-vs-intent diff for every device")
    with_intent(df)

    bk = sub.add_parser("backup", help="save every device's running config")
    with_intent(bk)

    rb = sub.add_parser("rollback", help="restore a device from its latest (or a given) backup")
    with_intent(rb)
    rb.add_argument("--device", required=True)
    rb.add_argument("--backup", help="explicit backup file (default: newest for this device)")

    rp = sub.add_parser("report", help="write an HTML report from a saved run record")
    rp.add_argument("--run", required=True, help="path to a run record JSON under the data dir")
    rp.add_argument("-o", "--report", required=True)
    rp.add_argument("--lang", choices=["en", "ar"], default="en")

    dm = sub.add_parser("demo", help="self-contained mock run with the bundled example (no real devices)")
    dm.add_argument("--lang", choices=["en", "ar"], default="en")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "report":
            record = RunRecord.model_validate(json.loads(Path(args.run).read_text(encoding="utf-8")))
            out = write_report(record, args.report, lang=args.lang)
            print(f"report written: {out}")
            return 0
        if args.command == "demo":
            return _demo(args)
        site = load_intent(args.intent)
        if args.command in {"preview", "diff"}:
            record = run(site, apply_changes=False, data_dir=args.data_dir)
            _print_run(record)
            return 0
        if args.command == "apply":
            if not args.apply:
                print("dry-run: nothing will be pushed. Re-run with --apply to change the devices.")
            record = run(site, apply_changes=args.apply, data_dir=args.data_dir)
            _print_run(record)
            if args.report:
                out = write_report(record, args.report, lang=args.lang)
                print(f"report written: {out}")
            return 0 if record.ok else 1
        if args.command == "backup":
            record = backup_only(site, data_dir=args.data_dir)
            _print_run(record)
            return 0 if record.ok else 1
        if args.command == "rollback":
            record = rollback(site, device_name=args.device, data_dir=args.data_dir, backup_file=args.backup)
            _print_run(record)
            return 0 if record.ok else 1
    except IntentError as exc:
        print(f"intent error: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


def _demo(args: argparse.Namespace) -> int:
    """Run the full flow against file-backed mock devices and write a report."""
    data = Path(args.data_dir)
    data.mkdir(parents=True, exist_ok=True)
    intent_path = Path(__file__).parent.parent.parent / "examples" / "site.yaml"
    if not intent_path.exists():  # installed package without the repo tree: build the example inline
        from .demo_intent import EXAMPLE_YAML

        intent_path = data / "example-site.yaml"
        intent_path.write_text(EXAMPLE_YAML, encoding="utf-8")
    site = load_intent(intent_path)
    for device in site.devices:  # point mock devices into the demo data dir
        device.running_config_path = str(data / f"{device.name}-running.cfg")
    # seed one device with an old config so the demo shows a real diff
    seed = data / "sw-core-01-running.cfg"
    if not seed.exists():
        seed.write_text("vlan 1\n name DEFAULT\nspanning-tree mode pvst\n", encoding="utf-8")
    preview = run(site, apply_changes=False, data_dir=data)
    print("=== preview (dry-run) ===")
    _print_run(preview)
    applied = run(site, apply_changes=True, data_dir=data)
    print("=== apply ===")
    _print_run(applied)
    out = write_report(applied, data / "report.html", lang=args.lang)
    print(f"report written: {out}")
    again = run(site, apply_changes=True, data_dir=data)
    print(f"idempotency check: {again.devices[0].status}")
    return 0 if applied.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
