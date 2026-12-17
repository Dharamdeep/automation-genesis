from copy import deepcopy

import pytest

from app import engine
from app.export import ExportPlan, refresh
from app.runtime import enterprise
from showcase.session import Session
from src.skill_factory.agent import engineer


def test_search(monkeypatch):
    monkeypatch.delenv("FACTORY_PROVIDER", raising=False)
    seed = enterprise()
    snapshots = [(deepcopy(seed), None) for _ in range(3)]
    draft, trace = engineer(snapshots, "1.0.0", budget=2)
    assert not draft and len(trace["attempts"]) == 2
    draft, trace = engineer(snapshots, "1.0.0")
    assert draft.program == ExportPlan(key="id", collision="require_equal")
    assert trace["tests"] == 21
    assert snapshots[0][0] == seed
    conflicting = deepcopy(seed)
    conflicting["report"][0]["amount"] += 1
    with pytest.raises(ValueError):
        refresh(conflicting, draft.program)
    missing = deepcopy(seed)
    missing["report"].pop(0)
    with pytest.raises(ValueError):
        refresh(missing, draft.program)


def test_signed_reuse_and_rollback(monkeypatch):
    s = Session("web", "build")
    try:
        for action in ("send", "confirm", "verify", "process"):
            row = s.advance(action)
        first = s.ticket
        assert row["guide"]["rollback"] and row["options"] == ["engineering", "reject"]
        assert not s.config
        with pytest.raises(ValueError):
            s.advance("security")
        s.advance("engineering")
        assert not s.config
        signed = s.advance("security")
        assert signed["release"]["digest"] == row["review"]["digest"]
        for a in ("repeat", "confirm", "verify"):
            s.advance(a)
        with monkeypatch.context() as fault:
            fault.setattr(engine, "verify", lambda *args: False)
            assert not s.advance("process")["verified"]
        execution = s.db.get("executions", s.ticket)
        assert execution["before"] == execution["after"]
        assert execution["events"][-2]["decision"] == "RESTORE"
        assert s.db.get("tickets", first)["status"] == "Escalated"
    finally:
        s.close()


def test_tamper():
    s = Session("web", "build")
    try:
        for action in ("send", "confirm", "verify", "process", "engineering"):
            s.advance(action)
        (s.bundle / "engineering.sig").write_text("00")
        assert s.advance("security")["state"] == "Release rejected"
        assert not s.config
    finally:
        s.close()


def test_unattended_reuse():
    s = Session("email", "build")
    try:
        while s.options:
            row = s.advance(s.options[0])
        assert row["verified"] and row["strategy"] == "REUSE"
        assert row["release_digest"] == s.pin
        assert row["tools"] == ["refresh_export", "probe"]
        assert not any(t["state"] == "Pending approval" for t in s.turns)
        assert len(s.db.all("tickets")) == 2
    finally:
        s.close()
