import sqlite3
from contextlib import closing

import pytest

from app.repository import connect, history
from src.skill_factory import validation


def test_factory_readonly(tmp_path, monkeypatch):
    monkeypatch.setenv("DB", str(tmp_path / "test.db"))
    with closing(connect()) as live:
        expected = live.get("state", "demo")
    with closing(history()) as snapshot:
        assert snapshot.get("state", "demo") == expected
        with pytest.raises(sqlite3.OperationalError):
            snapshot.put("state", expected)


def test_invalid_transform(monkeypatch):
    assert validation.check_transform()
    monkeypatch.setattr(validation, "repair", lambda row: row)
    assert not validation.check_transform()
