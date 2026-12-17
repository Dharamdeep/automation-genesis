import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DB", str(tmp_path / "in.db"))
    return TestClient(app)


def submit(client, **kw):
    data = (
        dict(
            channel="call",
            message="My CRM account is locked",
            event_id="evt1",
            consent=True,
            confidence=0.96,
        )
        | kw
    )
    return client.post("/contacts", json=data)


def confirm(client, item, ok=True):
    return client.post(
        "/contacts/" + item["id"] + "/simulate-confirmation",
        json=dict(confirmed=True, simulated_identity_check=ok),
    ).json()


@pytest.mark.parametrize("channel", ["call", "web", "chat", "email"])
def test_contact(client, channel):
    item = submit(client, channel=channel).json()
    assert item["status"] == "Review"
    assert client.get("/tickets").json() == []
    ready = confirm(client, item)
    assert confirm(client, item) == ready == submit(client, channel=channel).json()
    assert len(client.get("/tickets").json()) == 1
    assert submit(client, channel=channel, message="other").status_code == 409
    result = client.post("/tickets/" + ready["ticket_id"] + "/process").json()
    assert result["verified"] and result["channel"] == channel


@pytest.mark.parametrize(
    "fields",
    [
        dict(consent=False),
        dict(confidence=None),
        dict(confidence=0.6),
        dict(message="human"),
        dict(message="delete my CRM account"),
        dict(message="do not unlock my CRM"),
        dict(message="My CRM account is locked and so is a colleague's"),
    ],
)
def test_handoff(client, fields):
    item = submit(client, **fields).json()
    assert item["status"] == "Handoff" and confirm(client, item) == item
    assert client.get("/tickets").json() == []


def test_decline(client):
    assert confirm(client, submit(client).json(), False)["status"] == "Handoff"
    assert client.get("/tickets").json() == []
