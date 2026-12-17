import json

from app.bootstrap import ARTIFACT, approved, build
from app.engine import registry
from app.policy import load

data = ARTIFACT.with_name("history.csv").read_bytes()


def test_build_and_pin(tmp_path):
    output = build(data)
    assert output == json.loads(ARTIFACT.read_text())
    assert registry()["unlock"]["evidence"] == 4
    assert registry()["recover"]["evidence"] == 2
    assert output["workflows"]["recover"]["approval"]
    path = tmp_path / "candidate.json"
    assert not approved(load(), path)
    output["workflows"]["unlock"]["steps"] = ["grant"]
    path.write_text(json.dumps(output))
    assert not approved(load(), path)


def test_no_fixed_inventory(monkeypatch):
    rows = data.splitlines()
    subset = [rows[0], *[r for r in rows if b",CRM," in r]]
    assert list(build(b"\n".join(subset))["workflows"]) == ["unlock"]
    assert not build(b"\n".join(subset[:2]))["workflows"]
    assert not build(data.replace(b",manual,no,no,", b",manual,yes,no,"))["workflows"]
    monkeypatch.setattr("app.bootstrap.verify", lambda *args: False)
    assert not build(data)["workflows"]
