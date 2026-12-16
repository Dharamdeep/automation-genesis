import pytest
from pydantic import ValidationError

from app.policy import Call, Workflow, intercept, load


def test_gate(monkeypatch):
    p = load()

    def check(**kw):
        args = dict(
            p=p,
            agent="access",
            call=Call(tool="grant", target="Ari"),
            target="Ari",
            approved=True,
            mutations=0,
        )
        return intercept(**(args | kw))

    assert check() == "ALLOW"
    assert check(approved=False) == "APPROVAL_REQUIRED"
    for item in [
        dict(target="Bob"),
        dict(agent="unlock"),
        dict(role="guest"),
        dict(agent="none"),
        dict(mutations=1),
    ]:
        assert check(**item) == "DENY"
    p.freeze = True
    assert check() == "DENY"
    p.freeze = False
    p.maintenance_open = False
    assert check() == "DENY"
    monkeypatch.setenv("ENVIRONMENT", "production")
    assert check(call=Call(tool="profile", target="Ari")) == "DENY"
    with pytest.raises(ValidationError):
        Workflow(steps=[{"tool": "shell", "target": "Ari"}])
