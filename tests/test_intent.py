from __future__ import annotations

from pathlib import Path

import pytest

from campus_forge.intent import IntentError, load_intent, resolve_env


def test_missing_file(tmp_path: Path) -> None:
    with pytest.raises(IntentError, match="not found"):
        load_intent(tmp_path / "nope.yaml")


def test_bad_yaml(tmp_path: Path) -> None:
    bad = tmp_path / "bad.yaml"
    bad.write_text("devices: [unclosed", encoding="utf-8")
    with pytest.raises(IntentError, match="invalid YAML"):
        load_intent(bad)


def test_non_mapping(tmp_path: Path) -> None:
    bad = tmp_path / "list.yaml"
    bad.write_text("- just\n- a\n- list\n", encoding="utf-8")
    with pytest.raises(IntentError, match="mapping"):
        load_intent(bad)


def test_invalid_schema(tmp_path: Path) -> None:
    bad = tmp_path / "schema.yaml"
    bad.write_text("devices: []\n", encoding="utf-8")
    with pytest.raises(IntentError, match="validation"):
        load_intent(bad)


def test_resolve_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SECRET_X", "s3cret")
    assert resolve_env("SECRET_X") == "s3cret"
    with pytest.raises(IntentError, match="SECRET_Y"):
        resolve_env("SECRET_Y")
    assert resolve_env("SECRET_Y", required=False) is None
