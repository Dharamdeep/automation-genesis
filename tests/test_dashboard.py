import httpx
from fastapi.testclient import TestClient
from streamlit.testing.v1 import AppTest

from app.main import app


def test_dashboard(tmp_path, monkeypatch):
    monkeypatch.setenv("DB", str(tmp_path / "console.db"))
    client = TestClient(app)

    def send(method, url, **kwargs):
        return client.request(
            method, httpx.URL(url).path, json=kwargs["json"], headers=kwargs["headers"]
        )

    monkeypatch.setattr(httpx, "request", send)
    ui = AppTest.from_file("../dashboard.py", default_timeout=40).run()
    assert not ui.exception
    ui.button[0].click().run()
    assert not ui.exception and ui.metric[2].value == "1"
