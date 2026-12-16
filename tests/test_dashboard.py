from streamlit.testing.v1 import AppTest

from app.runtime import SCENARIOS


def test_dashboard(tmp_path, monkeypatch):
    monkeypatch.setenv("DB", str(tmp_path / "streamlit.db"))
    monkeypatch.setenv("MODE", "offline")
    app = AppTest.from_file("../dashboard.py", default_timeout=40).run()
    assert not app.exception

    def button(label):
        return next(b for b in app.button if b.label == label)

    for i, strategy in [(2, "GENESIS"), (3, "REUSE"), (4, "BLOCK")]:
        next(s for s in app.selectbox if s.label == "Load scenario").select(
            SCENARIOS[i]
        ).run()
        button("Process ticket").click().run()
        assert not app.exception
        assert strategy in app.subheader[0].value
        if i == 2:
            button("Reset enterprise state").click().run()
    assert button("Reset learning").disabled
    app.checkbox[0].check().run()
    button("Reset learning").click().run()
    assert app.metric[3].value == "2"
