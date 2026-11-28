# Campus Forge

[![CI](https://github.com/hassanehab2004zag/campus-forge/actions/workflows/ci.yml/badge.svg)](https://github.com/hassanehab2004zag/campus-forge/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**[النسخة العربية](README.ar.md)**

Intent-driven campus LAN automation, free and open source. Describe your switching
infrastructure once in a YAML file and Campus Forge generates and pushes the Cisco IOS
configuration for you: **VLANs, trunk ports, VTP, HSRP, LACP/port-channels and STP**.

Built as a learning/lab companion for network automation courses (Netmiko + Python).
It is safe by default: every command is a dry-run until you pass `--apply`, a backup is
taken before every change, and rollback is one command away.

## Features

- **One YAML intent file** describes VLANs, VTP, STP priorities, access ports, trunks,
  LACP port-channels and HSRP groups for the whole site.
- **Jinja2 templates** render clean, ordered Cisco IOS configuration.
- **Dry-run by default** with a unified diff of running config vs intent, before anything is pushed.
- **Backup before change**, verify after change, and `rollback` restores the previous config.
- **Mock backend** (file-backed) so you can learn and test the full workflow with zero
  real devices, plus a Netmiko backend for real lab gear.
- **Bilingual HTML change report** (English/Arabic, RTL) you can open on your phone.
- Tests (88% coverage), ruff, mypy strict, GitHub Actions CI.

## Install

```bash
git clone https://github.com/hassanehab2004zag/campus-forge && cd campus-forge
python -m venv .venv && .venv\Scripts\activate   # on Linux/macOS: source .venv/bin/activate
pip install -e .
# only for real lab devices over SSH:
pip install -e ".[device]"
```

## Quick start (mock, no devices needed)

```bash
campus-forge demo
```

This runs the full preview → apply → verify cycle against file-backed mock switches and
writes `campus-data/report.html`.

## Use it for real

1. Copy `examples/site.yaml` and edit it: your devices, VLANs, trunks, HSRP groups.
2. For real devices set `backend: netmiko` and put credentials in env vars
   (`CAMPUS_USERNAME`, `CAMPUS_PASSWORD`, optionally `CAMPUS_ENABLE`), never in the YAML.
3. Preview: `campus-forge preview -i site.yaml` (shows the diff, pushes nothing).
4. Apply: `campus-forge apply -i site.yaml --apply -o report.html --lang ar`.
5. Roll back a switch: `campus-forge rollback -i site.yaml --device sw-core-01`.

> Always test in a lab first, and get approval before running automation against a
> production network.

## How it compares

This tool is the "push" half of network automation; its sibling project
[NetGuard](https://github.com/hassanehab2004zag/netguard) is the "watch" half
(backup, compliance audit, drift detection).

## License

MIT - see [LICENSE](LICENSE).
