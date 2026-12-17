import pytest
from fastapi.testclient import TestClient

from app.release import demo_config
from showcase.server import app
from showcase.session import Session


@pytest.fixture
def client():
    with TestClient(app) as client:
        yield client


@pytest.mark.parametrize(
    "scenario,final",
    [
        ("reuse", "unlocked"),
        ("compose", "granted"),
        ("prevent", "prevent"),
        ("build", "fixed"),
        ("human", "handoff"),
        ("block", "blocked"),
    ],
)
def test_demo(client, scenario, final):
    payload = dict(action="send", scenario=scenario)
    for _ in range(16):
        data = client.post("/desk/step", json=payload).json()
        turn = data["turn"]
        if not turn["options"]:
            break
        payload = dict(
            token=data["token"], revision=data["revision"], action=turn["options"][0]
        )
    assert turn["clip"] == final
    assert (
        client.post(
            "/desk/step", json=dict(token=data["token"], action="process")
        ).status_code
        == 409
    )
    result = client.get("/desk/evidence", headers={"x-case": data["token"]}).json()
    assert result["chain_valid"]
    if final == "fixed":
        assert result["tickets"][0]["status"] == "Escalated"
        assert result["tickets"][-1]["status"] == "Closed"
        assert result["executions"][-1]["strategy"] == "REUSE"
        assert demo_config.get() is None
    if final == "prevent":
        assert result["prevention"][0]["signal"]["current"]["tickets"] == 7


def test_unknown_retries_then_hands_off():
    s = Session("call", "reuse")
    try:
        assert s.advance("send", "unclear", 0.1)["state"] == "Clarify"
        assert s.advance("send", "unclear", 0.1)["state"] == "Escalated"
        assert not s.db.all("executions")
    finally:
        s.close()


@pytest.mark.parametrize(
    "scenario,end,action",
    [
        ("compose", "Rejected", "decline"),
        ("build", "Release rejected", "reject"),
        ("reuse", "Escalated", "human"),
    ],
)
def test_decline(scenario, end, action):
    s = Session("email", scenario)
    try:
        while action not in s.options:
            s.advance(s.options[0])
        assert s.advance(action)["state"] == end
        assert not s.config
        assert not any(e["verified"] for e in s.db.all("executions"))
    finally:
        s.close()


def test_audio_contract(client, tmp_path, monkeypatch):
    from showcase import server

    monkeypatch.setattr(server, "MODEL", tmp_path)
    assert client.get("/desk/config").json()["speech"] is False
    assert client.post("/desk/speech").status_code == 503
    (tmp_path / "am").mkdir()
    (tmp_path / "am/final.mdl").touch()
    assert client.post("/desk/speech").status_code == 415
    headers = {"content-type": "application/octet-stream"}
    assert client.post("/desk/speech", content=b"a", headers=headers).status_code == 400
    assert (
        client.post("/desk/speech", content=b"x" * 480002, headers=headers).status_code
        == 413
    )
    monkeypatch.setattr(
        server, "recognize", lambda pcm: dict(text="human", confidence=1.0)
    )
    assert (
        client.post("/desk/speech", content=b"xx", headers=headers).json()["text"]
        == "human"
    )
    assert client.get("/desk/evidence").status_code == 404
