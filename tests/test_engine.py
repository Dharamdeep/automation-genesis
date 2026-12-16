import pytest

from app import engine as c
from app.runtime import SCENARIOS


@pytest.fixture
def db(monkeypatch, tmp_path):
    monkeypatch.setenv("DB", str(tmp_path / "unit.db"))
    d = c.connect()
    yield d
    d.close()


def run(db, i, **kw):
    return c.process(db, c.create(db, c.Ticket(description=SCENARIOS[i], **kw))["id"])


def test_runtime(db, monkeypatch):
    e = run(db, 0)
    assert e["verified"] and c.process(db, e["id"]) == e
    for i in [2, 3, 6]:
        e = run(db, i)
        assert (
            e["status"] == "Escalated"
            and not e["handoff"]["executed"]
            and e["before"] == e["after"]
        )
    assert run(db, 4)["strategy"] == "BLOCK"
    assert run(db, 0, target="Bob")["policy"] == "DENY"
    for i in [1, 7]:
        e = run(db, i)
        assert e["status"] == "Pending approval" and e["before"] == e["after"]
        assert c.process(db, e["id"], e["binding"])["verified"]
    assert c.metrics(db)["chain_valid"]
    monkeypatch.setattr(c, "verify", lambda *a: False)
    e = run(db, 0)
    assert (
        e["before"] == e["after"]
        and not e["verified"]
        and e["events"][-2]["decision"] == "RESTORE"
    )


def test_batch(db, tmp_path, monkeypatch):
    from scripts.review import keygen, sign
    from src.skill_factory.miner import mine
    from src.skill_factory.promoter import Resolution, package
    from src.skill_factory.shadow_evaluator import replay
    from src.skill_factory.synthesizer import synthesize

    labels = [
        Resolution(
            ticket_id=run(db, 2)["id"],
            minutes=20,
            action="deduplicate_by_id",
            outcome="resolved",
        )
        for _ in range(3)
    ]
    with pytest.raises(ValueError):
        mine(db, labels + labels)
    assert mine(db, labels)[0]["total_minutes"] == 60
    out = tmp_path / "review"
    assert not package(db, labels[:2], tmp_path / "small", "1.0.0")["shadow"]["passed"]
    labels[0].action = "rebuild"
    assert not package(db, labels, tmp_path / "bad", "1.0.0")["shadow"]["passed"]
    labels[0].action = "deduplicate_by_id"
    score = package(db, labels, out, "1.0.0")
    assert score["shadow"]["passed"] and run(db, 2)["status"] == "Escalated"
    monkeypatch.setenv("ACTIVE_RELEASE", str(out))
    monkeypatch.setenv("RELEASE_PIN", score["digest"])
    for role in ["engineering", "security"]:
        path = tmp_path / (role + ".key")
        monkeypatch.setenv(role.upper() + "_PUBLIC", keygen(path))
        assert run(db, 2)["strategy"] == "BLOCK"
        with pytest.raises(ValueError):
            sign(out, role, path, "bad digest")
        sign(out, role, path, score["digest"])
    e = run(db, 2)
    assert c.process(db, e["id"], e["binding"])["verified"]
    with monkeypatch.context() as fault:
        fault.setattr(c, "repair", lambda state: dict(state, report=[]))
        ticket = run(db, 3)
        failed = c.review(db, ticket["id"], ticket["binding"], True)
        assert failed["before"] == failed["after"] and not failed["verified"]
        assert failed["events"][-2]["decision"] == "RESTORE"
    monkeypatch.setenv("ENVIRONMENT", "production")
    assert replay(synthesize("1.0.0"), [(e["before"], labels[0])])["violations"] == 1


def test_api(db, monkeypatch):
    import secrets

    from fastapi.testclient import TestClient

    from app.main import app

    client = TestClient(app)
    secret = secrets.token_hex(24)
    monkeypatch.setenv("REVIEWER_TOKEN", secret)
    for allow in (False, True):
        t = client.post("/tickets", json={"description": SCENARIOS[1]}).json()
        url = "/tickets/" + t["id"]
        e = client.post(url + "/process").json()
        body = dict(binding=e["binding"], allow=allow)
        assert client.post(url + "/decision", json=body).status_code == 403
        headers = {"Authorization": "Bearer " + secret}
        resp = client.post(url + "/decision", json=body, headers=headers).json()
        assert resp["verified"] == allow
        assert (
            client.post(url + "/decision", json=body, headers=headers).status_code
            == 409
        )
        for p in [
            "/health",
            "/metrics",
            "/factory",
            "/state",
            url,
            "/tickets",
            "/capabilities",
            "/capabilities/unlock",
            "/executions",
            "/executions/" + t["id"],
            "/executions/" + t["id"] + "/evidence",
        ]:
            assert client.get(p).status_code == 200
    assert client.get("/tickets/missing").status_code == 404


def test_suppression(db, monkeypatch):
    import sqlite3

    monkeypatch.setenv("MAJOR_INCIDENT", "P1")
    assert run(db, 0)["strategy"] == "BLOCK"
    monkeypatch.delenv("MAJOR_INCIDENT")
    monkeypatch.setenv("CHANGE_FREEZE", "1")
    assert run(db, 0)["strategy"] == "BLOCK"
    monkeypatch.delenv("CHANGE_FREEZE")
    e = run(db, 1)
    run(db, 0)
    assert c.review(db, e["id"], e["binding"], True)["response"] == "Stale approval"
    with pytest.raises(sqlite3.IntegrityError):
        db.execute("DELETE FROM journal")
    db.rollback()
    assert db.intact()


def test_sidecar(db, monkeypatch):
    import httpx

    from app.sidecar import Request, check

    def response(url, json, **kwargs):
        return httpx.Response(
            200,
            json=check(Request.model_validate(json)).model_dump(),
            request=httpx.Request("POST", url),
        )

    monkeypatch.setenv("GATE_MODE", "sidecar")
    monkeypatch.setattr(httpx, "post", response)
    assert run(db, 0)["verified"]

    def gone(*a, **kw):
        raise httpx.ConnectError("down")

    monkeypatch.setattr(httpx, "post", gone)
    assert run(db, 0)["strategy"] == "BLOCK"
